/**
 * The per-site solver (docs/CLASSIC_SITES_PLAN.md 4.3, pass CS): a state search over one site's maps, outside the
 * progression verifier (no verifier entry imports it, so an edit costs no mutation-cache refill). A state is (map,
 * cell, the site's own flags, the sequence progress). Steps come from `fieldRules.fieldStep`, levers from
 * `fieldRulesSites.inspectOutcome` and plates from `sequenceStep`, the rules the game runs.
 *
 * A way out through a door re-enters the site at any of its other doors whose `reachNeeds` the state holds (CS-1 fix:
 * the beacon tower's lever raises the causeway to the cove's islet door).
 *
 * Checks: (S1) every chest, the boss and every anchor reachable from each door; (S2) from every reachable state a
 * way out of the site (a transition to a non-site map), without the EXIT spell; (S2') the same from each state
 * reloaded (its in-memory counters at their initial values); (S3) every transition names an existing map and
 * entrance; (S4) each site flag a site map reads is load-bearing (a chest, an anchor, the boss or the way out needs
 * it) or listed in `shortcuts`; (S5) every floor has a path to a floor with a door.
 */
import { fieldStep, type FieldState } from '../systems/fieldRules.js';
import { inspectOutcome, sequenceStep } from '../systems/fieldRulesSites.js';
import { SITE_FLAG } from '../core/GameFlags.js';
import type { MapData, MapTransition, SiteData } from '../types/index.js';
import { s3, s5, siteReadFlags, targets } from './siteChecks.js';
export { siteReadFlags } from './siteChecks.js';

export interface SiteSolverInput {
  site: SiteData;
  /** The site's maps by id. */
  maps: ReadonlyMap<string, MapData>;
  /** Flags and items held at the start (the band stage's ancestors' grants, plus the site's `needs`). */
  flags: readonly string[];
  items: readonly string[];
  /** The entrances of a non-site map (S3: a door's way back must arrive somewhere), or null when it is unknown. */
  outsideEntrances: (mapId: string) => ReadonlySet<string> | null;
  /** S4 probes: these flags can never be set. */
  forbid?: ReadonlySet<string>;
}

export interface SiteSolverResult {
  ok: boolean;
  failures: string[];
  /** Reachable states (the fresh-load search). */
  states: number;
  /** Per check, its failures (empty when it holds). */
  checks: Record<'S1' | 'S2' | 'S2r' | 'S3' | 'S4' | 'S5', string[]>;
}

interface State {
  map: string;
  x: number;
  y: number;
  flags: string[];
  progress: [string, number][];
}

const DIRS = [[0, 1], [0, -1], [-1, 0], [1, 0]] as const;
const EXIT = '<exit>';

const keyOf = (s: State): string => `${s.map}|${s.x},${s.y}|${s.flags.join(',')}|${s.progress.map(([k, v]) => `${k}=${v}`).join(',')}`;

/** The arrival cell of a transition into one of the site's maps, or null. */
function arrival(maps: ReadonlyMap<string, MapData>, t: MapTransition): { map: string; x: number; y: number } | null {
  const m = maps.get(t.targetMap);
  if (!m) return null;
  if (t.targetEntrance !== undefined) {
    const e = m.entrances?.[t.targetEntrance];
    return e ? { map: m.id, x: e[0], y: e[1] } : null;
  }
  return { map: m.id, x: t.targetX, y: t.targetY };
}

class Graph {
  readonly nodes = new Map<string, State>();
  readonly edges = new Map<string, Set<string>>();
  /** Per chest / boss / anchor target, whether some state reaches it (for S1 and S4). */
  readonly reached = new Set<string>();

  constructor(private readonly input: SiteSolverInput) {}

  private fieldState(s: State): FieldState {
    return { flags: new Set([...this.input.flags, ...s.flags]), items: new Set(this.input.items), mode: 'walking', vehicles: [] };
  }

  private withFlags(s: State, set: readonly string[], clear: readonly string[]): string[] {
    const own = (f: string): boolean => SITE_FLAG.test(f) && !this.input.forbid?.has(f);
    const out = new Set(s.flags);
    for (const f of clear) out.delete(f);
    for (const f of set) if (own(f)) out.add(f);
    return [...out].sort();
  }

  /** The successors of a state: steps, plates, lever pulls; EXIT for a way out of the site. */
  private successors(s: State): Array<State | typeof EXIT> {
    const map = this.input.maps.get(s.map)!;
    const fs = this.fieldState(s);
    const out: Array<State | typeof EXIT> = [];
    for (const [dx, dy] of DIRS) {
      const to = { x: s.x + dx, y: s.y + dy };
      const inspect = inspectOutcome(map, to, fs.flags);
      if (inspect && (inspect.setFlags.length || inspect.clearFlags.length)) {
        out.push({ ...s, flags: this.withFlags(s, inspect.setFlags, inspect.clearFlags) });
      }
      const r = fieldStep(map, s, to, fs);
      if (!r.ok) continue;
      let flags = this.withFlags(s, r.setFlags, []);
      if (r.transition) {
        const a = arrival(this.input.maps, r.transition);
        if (!this.input.maps.has(r.transition.targetMap)) {
          out.push(EXIT);
          // CS-1 fix: out on the world (or the town), the party may walk to any other door of the site whose
          // `reachNeeds` it now holds (the doors share one component with the site's elements on: world.py's `sites`)
          for (const d of this.input.site.doors) {
            const e = this.input.maps.get(d.target)?.entrances?.[d.targetEntrance];
            if (e && (d.reachNeeds ?? []).every((f) => flags.includes(f))) out.push({ map: d.target, x: e[0], y: e[1], flags, progress: [] });
          }
        }
        else if (a) out.push({ ...a, flags, progress: [] });  // a new map: no sequence started (D-CS6)
        continue;
      }
      if (r.encounter) {
        this.reached.add(`boss:${r.encounter.flag}`);
        flags = this.withFlags({ ...s, flags }, [r.encounter.flag], []);
      }
      const seq = sequenceStep(map, new Map(s.progress), to, new Set([...this.input.flags, ...flags]));
      flags = this.withFlags({ ...s, flags }, seq.setFlags, []);
      out.push({ map: s.map, x: to.x, y: to.y, flags, progress: [...seq.progress.entries()].filter(([, v]) => v > 0).sort() });
    }
    return out;
  }

  /** Marks what the state's cell reaches: chests talked to from a 4-neighbour, anchors stood on (or beside). */
  private mark(s: State): void {
    const map = this.input.maps.get(s.map)!;
    for (const [dx, dy] of [[0, 0], ...DIRS]) {
      const x = s.x + dx;
      const y = s.y + dy;
      for (const n of map.npcs) if (n.x === x && n.y === y && n.chestFlag) this.reached.add(`chest:${n.chestFlag}`);
      for (const [name, [ax, ay]] of Object.entries(map.entrances ?? {})) {
        if (ax === x && ay === y && name.includes('_anchor_')) this.reached.add(`anchor:${name}`);
      }
    }
  }

  explore(starts: State[]): void {
    const queue = starts.filter((s) => !this.nodes.has(keyOf(s)));
    for (const s of queue) this.nodes.set(keyOf(s), s);
    for (let i = 0; i < queue.length; i++) {
      const s = queue[i];
      const k = keyOf(s);
      this.mark(s);
      const next = new Set<string>();
      for (const n of this.successors(s)) {
        if (n === EXIT) { next.add(EXIT); continue; }
        const nk = keyOf(n);
        next.add(nk);
        if (!this.nodes.has(nk)) { this.nodes.set(nk, n); queue.push(n); }
      }
      this.edges.set(k, next);
    }
  }

  /** The states from which EXIT is reachable. */
  good(): Set<string> {
    const back = new Map<string, string[]>();
    for (const [k, ns] of this.edges) for (const n of ns) back.set(n, [...(back.get(n) ?? []), k]);
    const out = new Set<string>([EXIT]);
    const queue = [EXIT];
    for (let i = 0; i < queue.length; i++) {
      for (const p of back.get(queue[i]) ?? []) if (!out.has(p)) { out.add(p); queue.push(p); }
    }
    return out;
  }
}

/** The start states: each door's arrival in the site, with its `reachNeeds`. */
function doorStarts(input: SiteSolverInput): Array<{ door: string; state: State | null }> {
  return input.site.doors.map((d) => {
    const m = input.maps.get(d.target);
    const e = m?.entrances?.[d.targetEntrance];
    const flags = [...new Set((d.reachNeeds ?? []).filter((f) => SITE_FLAG.test(f)))].sort();
    return { door: `${d.map}:${d.entrance}`, state: e ? { map: d.target, x: e[0], y: e[1], flags, progress: [] } : null };
  });
}

function search(input: SiteSolverInput): { graph: Graph; starts: Array<{ door: string; state: State | null }> } {
  const graph = new Graph(input);
  const starts = doorStarts(input);
  graph.explore(starts.flatMap((d) => (d.state ? [d.state] : [])));
  return { graph, starts };
}

/** Runs S1-S5 and S2' for one site. */
export function solveSite(input: SiteSolverInput): SiteSolverResult {
  const checks: SiteSolverResult['checks'] = { S1: [], S2: [], S2r: [], S3: s3(input), S4: [], S5: s5(input) };
  const want = targets(input);
  const perDoor = doorStarts(input);
  for (const d of perDoor) {
    if (!d.state) { checks.S1.push(`door ${d.door}: its target entrance is missing`); continue; }
    const g = new Graph(input);
    g.explore([d.state]);
    for (const t of want) if (!g.reached.has(t)) checks.S1.push(`door ${d.door}: ${t} unreachable`);
  }
  const { graph } = search(input);
  const fresh = new Map(graph.nodes);
  const reloads = [...fresh.values()].filter((s) => s.progress.length > 0).map((s) => ({ ...s, progress: [] }));
  graph.explore(reloads);
  const good = graph.good();
  for (const [k, s] of fresh) if (!good.has(k)) checks.S2.push(`no way out from ${s.map} (${s.x},${s.y}) [${s.flags.join(' ')}]`);
  for (const s of reloads) if (!good.has(keyOf(s))) checks.S2r.push(`no way out after a reload at ${s.map} (${s.x},${s.y})`);
  checks.S2 = checks.S2.slice(0, 10);
  if (!checks.S1.length) {
    const shortcuts = new Set(input.site.shortcuts ?? []);
    for (const f of siteReadFlags(input.maps)) {
      if (shortcuts.has(f)) continue;
      const probe = new Graph({ ...input, forbid: new Set([f]) });
      probe.explore(perDoor.flatMap((d) => (d.state && !d.state.flags.includes(f) ? [d.state] : [])));   // a door that needs f is shut
      const lost = want.filter((t) => !probe.reached.has(t));
      const out = probe.good();
      const stuck = [...probe.nodes.keys()].some((k) => !out.has(k));
      if (!lost.length && !stuck) checks.S4.push(`${f} gates nothing (list it in shortcuts)`);
    }
  }
  const failures = Object.entries(checks).flatMap(([c, fs]) => fs.map((f) => `${c} ${f}`));
  return { ok: failures.length === 0, failures, states: fresh.size, checks };
}
