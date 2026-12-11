/**
 * The site solver's state graph (docs/CLASSIC_SITES_PLAN.md 4.3, pass CS): a breadth-first search over one site's
 * maps. A state is (map, cell, the site's own flags, the sequence progress). Steps come from `fieldRules.fieldStep`,
 * levers from `fieldRulesSites.inspectOutcome` and plates from `sequenceStep`, the rules the game runs.
 *
 * A way out through a door re-enters the site at any of its other doors whose `reachNeeds` the state holds (CS-1 fix:
 * the beacon tower's lever raises the causeway to the cove's islet door).
 *
 * CS-1L: every state keeps the edge it was first reached by (its BFS parent and the action: a step, a lever pull or a
 * walk outside to another door), so `routeTo` gives a shortest witness route (the browser walkthrough's, L8), and
 * every way out is recorded by its transition cell (the gate check, L3).
 *
 * CS-5: a step onto a gust cell is pushed on (`gustFrom`); a crack cell's mark is kept in the state's progress
 * (`~crack:x,y`, cleared on a new map like a sequence's), so a second step onto it drops the party (`crackStep`).
 *
 * CS-6 (M11): a map's tide and flame counters ride in the state's progress list (`#tide`, `#timer:<id>`,
 * `fieldRulesTide.ts`), so a state is also its counters; a step reads the flags they derive before it and counts
 * after it, a lever's timer start flag restarts its timer, and a new map (or a reload, S2') starts them afresh.
 */
import { fieldStep, type FieldState } from '../systems/fieldRules.js';
import { inspectOutcome, sequenceStep } from '../systems/fieldRulesSites.js';
import { rideAt } from '../systems/fieldRulesRails.js';
import { slideFrom } from '../systems/fieldRulesIce.js';
import { crackStep, gustFrom } from '../systems/fieldRulesWind.js';
import { counterStep, derivedFlags, splitProgress, startFlags, startTimers } from '../systems/fieldRulesTide.js';
import { SITE_FLAG } from '../core/GameFlags.js';
import type { MapData, MapNPC, MapTransition, SiteData } from '../types/index.js';

/** What the solver searches: one site, its maps and the start state of its band. */
export interface SiteSolverInput {
  site: SiteData;
  /** The site's maps by id. */
  maps: ReadonlyMap<string, MapData>;
  /** Flags and items held at the start (the band stage's ancestors' grants, plus the site's `needs`). */
  flags: readonly string[];
  items: readonly string[];
  /** The entrances of a non-site map (S3: a door's way back must arrive somewhere), or null when it is unknown. */
  outsideEntrances: (mapId: string) => ReadonlySet<string> | null;
  /** S4 / S6 probes: these flags can never be set. */
  forbid?: ReadonlySet<string>;
  /** CS-3 S6 probes: these rail lines (ids) never run (their carts stay put; a step onto one is a plain step). */
  noLines?: ReadonlySet<string>;
  blocked?: ReadonlySet<string>; bossCheck?: boolean;   // S7: `blocked` cells (`map:x,y`, shut triggers) never entered
}

export interface SiteState {
  map: string;
  x: number;
  y: number;
  flags: string[];
  progress: [string, number][];
}

/** How a state was reached: a step in a direction, a lever pulled in a direction (the hero stays), or a walk
 *  outside from the way out at `from` to the door `door` (index into `site.doors`). */
export type SiteAction =
  | { kind: 'step'; dx: number; dy: number }
  | { kind: 'use'; dx: number; dy: number }
  | { kind: 'outside'; door: number; from: { map: string; x: number; y: number } };

export const DIRS = [[0, 1], [0, -1], [-1, 0], [1, 0]] as const;
export const EXIT = '<exit>';

export const keyOf = (s: SiteState): string =>
  `${s.map}|${s.x},${s.y}|${s.flags.join(',')}|${s.progress.map(([k, v]) => `${k}=${v}`).join(',')}`;

type Next = { state: SiteState; act: SiteAction } | { exit: string; act: SiteAction };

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

export class SiteGraph {
  readonly nodes = new Map<string, SiteState>();
  readonly edges = new Map<string, Set<string>>();
  /** The edge each state was first reached by (absent for a start). */
  readonly parent = new Map<string, { from: string; act: SiteAction }>();
  /** Per chest / boss / anchor / way out (`exit:<map>:<x>,<y>`), whether some state reaches it. */
  readonly reached = new Set<string>();
  /** Per way out (`exit:<map>:<x>,<y>`), the state and step it was first taken from. */
  readonly exits = new Map<string, { from: string; act: SiteAction }>();

  constructor(private readonly input: SiteSolverInput) {}

  private fieldState(s: SiteState): FieldState {
    const map = this.input.maps.get(s.map);
    const derived = map?.tide || map?.timers ? derivedFlags(map, splitProgress(s.progress).counters, this.input.forbid) : [];
    return { flags: new Set([...this.input.flags, ...s.flags, ...derived]), items: new Set(this.input.items), mode: 'walking', vehicles: [] };
  }

  /** CS-6 (M11): a progress list from the sequences' entries and the counters (sorted, zeros dropped). */
  private static progressOf(seq: ReadonlyMap<string, number>, counters: ReadonlyMap<string, number>): [string, number][] {
    return [...seq.entries(), ...counters.entries()].filter(([, v]) => v > 0).sort();
  }

  private withFlags(s: Pick<SiteState, 'flags'>, set: readonly string[], clear: readonly string[]): string[] {
    const own = (f: string): boolean => SITE_FLAG.test(f) && !this.input.forbid?.has(f);
    const out = new Set(s.flags);
    for (const f of clear) out.delete(f);
    for (const f of set) if (own(f)) out.add(f);
    return [...out].sort();
  }

  /** The successors of a state: steps, plates, lever pulls; an exit for a way out of the site. */
  private successors(s: SiteState): Next[] {
    const map = this.input.maps.get(s.map)!;
    const fs = this.fieldState(s);
    const out: Next[] = [];
    const { seq: seq0, counters } = splitProgress(s.progress);
    const starts = startFlags(map);
    for (const [dx, dy] of DIRS) {
      const to = { x: s.x + dx, y: s.y + dy };
      const inspect = inspectOutcome(map, to, fs.flags);
      if (inspect && (inspect.setFlags.length || inspect.clearFlags.length)) {
        const lit = inspect.setFlags.filter((f) => starts.has(f) && !this.input.forbid?.has(f));   // CS-6: a timer lit
        const progress = lit.length ? SiteGraph.progressOf(seq0, startTimers(map, counters, lit)) : s.progress;
        out.push({ state: { ...s, flags: this.withFlags(s, inspect.setFlags.filter((f) => !starts.has(f)), inspect.clearFlags), progress },
          act: { kind: 'use', dx, dy } });
      }
      const r0 = this.input.blocked?.has(`${s.map}:${to.x},${to.y}`) ? null : fieldStep(map, s, to, fs); if (!r0?.ok) continue;
      const step: SiteAction = { kind: 'step', dx, dy };
      let flags = this.withFlags(s, r0.setFlags, []);
      // CS-3 (M5): a step onto a parked cart rides its line to the end (a transition on it ends the ride there)
      const ride = r0.transition ? null : rideAt(map, to, new Set([...this.input.flags, ...flags]));
      const rode = ride && !this.input.noLines?.has(ride.line.id) ? ride : null;
      // CS-4 (M5 ice): a step onto glare ice slides on to its stop (a transition on the way ends it there)
      const slid = r0.transition || rode || !map.slick?.length ? null
        : slideFrom(map, s, to, { ...fs, flags: new Set([...this.input.flags, ...flags]) });
      const pushed = r0.transition || rode || slid || !map.gusts?.length ? null
        : gustFrom(map, to, { ...fs, flags: new Set([...this.input.flags, ...flags]) });
      const moved = rode ?? slid ?? pushed;
      const end = moved ? moved.cells[moved.cells.length - 1] : to;
      const r = moved ? { ...r0, transition: moved.transition, encounter: undefined } : r0;
      if (rode) this.reached.add(`line:${rode.line.id}`);
      if (r.transition) {
        const a = arrival(this.input.maps, r.transition);
        if (!this.input.maps.has(r.transition.targetMap)) {
          const exit = `exit:${s.map}:${end.x},${end.y}`;
          out.push({ exit, act: step });
          // out on the world (or the town), the party may walk to any other door of the site whose `reachNeeds` it
          // now holds (the doors share one component with the site's elements on: world.py's `sites`)
          this.input.site.doors.forEach((d, i) => {
            const e = this.input.maps.get(d.target)?.entrances?.[d.targetEntrance];
            if (e && (d.reachNeeds ?? []).every((f) => flags.includes(f))) {
              out.push({ state: { map: d.target, x: e[0], y: e[1], flags, progress: [] },
                act: { kind: 'outside', door: i, from: { map: s.map, x: end.x, y: end.y } } });
            }
          });
        } else if (a) out.push({ state: { ...a, flags, progress: [] }, act: step });  // a new map: no sequence started (D-CS6)
        continue;
      }
      if (r.encounter) {
        this.reached.add(`boss:${r.encounter.flag}`);
        flags = this.withFlags({ flags }, [r.encounter.flag], []);
      }
      const crack = moved || !map.cracks?.length ? null
        : crackStep(map, to, new Set(s.progress.filter(([k]) => k.startsWith('~crack:')).map(([k]) => k)), (f) => flags.includes(f));
      if (crack?.fall) {                                     // CS-5 (M9): the marked nest floor gives way
        if (crack.setFlags?.length) flags = this.withFlags({ flags }, crack.setFlags, []);   // CS-L181: the broken bridge
        const a = arrival(this.input.maps, { x: to.x, y: to.y, targetMap: crack.fall.map, targetEntrance: crack.fall.entrance });
        if (a) out.push({ state: { ...a, flags, progress: [] }, act: step });
        continue;
      }
      const marks: [string, number][] = crack ? [...crack.marked].filter((k) => !s.progress.some(([p]) => p === k)).map((k) => [k, 1]) : [];
      const seq = sequenceStep(map, new Map([...seq0, ...marks]), to, new Set([...this.input.flags, ...flags]));
      flags = this.withFlags({ flags }, seq.setFlags, []);
      const counted = map.tide || map.timers ? counterStep(map, counters) : counters;   // CS-6: one step counted
      out.push({ state: { map: s.map, x: end.x, y: end.y, flags, progress: SiteGraph.progressOf(seq.progress, counted) }, act: step });
    }
    return out;
  }

  /** Marks what the state's cell reaches: chests talked to from a 4-neighbour, anchors stood on (or beside). */
  private mark(s: SiteState): void {
    const map = this.input.maps.get(s.map)!;
    const has = (f: string): boolean => s.flags.includes(f) || this.input.flags.includes(f);
    const here = (n: MapNPC): boolean => (!n.showIf || has(n.showIf)) && !(n.hideIf && has(n.hideIf));   // CS-L182: a hidden chest
    for (const [x, y] of [[0, 0], ...DIRS].map(([dx, dy]) => [s.x + dx, s.y + dy])) {
      for (const n of map.npcs) if (n.x === x && n.y === y && n.chestFlag && here(n)) this.reached.add(`chest:${n.chestFlag}`);
      for (const [name, [ax, ay]] of Object.entries(map.entrances ?? {})) {
        if (ax === x && ay === y && name.includes('_anchor_')) this.reached.add(`anchor:${name}`);
      }
    }
  }

  explore(starts: SiteState[]): void {
    const queue = starts.filter((s) => !this.nodes.has(keyOf(s)));
    for (const s of queue) this.nodes.set(keyOf(s), s);
    for (let i = 0; i < queue.length; i++) {
      const s = queue[i];
      const k = keyOf(s);
      this.mark(s);
      const next = new Set<string>();
      for (const n of this.successors(s)) {
        if ('exit' in n) {
          next.add(EXIT);
          this.reached.add(n.exit);
          if (!this.exits.has(n.exit)) this.exits.set(n.exit, { from: k, act: n.act });
          continue;
        }
        const nk = keyOf(n.state);
        next.add(nk);
        if (!this.nodes.has(nk)) { this.nodes.set(nk, n.state); this.parent.set(nk, { from: k, act: n.act }); queue.push(n.state); }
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

  /** The cells (`map:x,y`) some state stands on. */
  cells(): Set<string> {
    return new Set([...this.nodes.values()].map((s) => `${s.map}:${s.x},${s.y}`));
  }

  /** The route from a start to the state `key`: each step's action and the state it reaches (BFS: shortest). */
  routeTo(key: string): Array<{ act: SiteAction; state: SiteState }> {
    const out: Array<{ act: SiteAction; state: SiteState }> = [];
    for (let k = key, p = this.parent.get(k); p; k = p.from, p = this.parent.get(k)) out.unshift({ act: p.act, state: this.nodes.get(k)! });
    return out;
  }
}

/** The start states: each door's arrival in the site, with its `reachNeeds`. */
export function doorStarts(input: SiteSolverInput): Array<{ door: string; state: SiteState | null }> {
  return input.site.doors.map((d) => {
    const m = input.maps.get(d.target);
    const e = m?.entrances?.[d.targetEntrance];
    const flags = [...new Set((d.reachNeeds ?? []).filter((f) => SITE_FLAG.test(f)))].sort();
    return { door: `${d.map}:${d.entrance}`, state: e ? { map: d.target, x: e[0], y: e[1], flags, progress: [] } : null };
  });
}
