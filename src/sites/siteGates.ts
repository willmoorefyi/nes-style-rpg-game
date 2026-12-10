/**
 * CS-1L, lesson L3 (docs/CLASSIC_SITES_PLAN.md 18): gates are real gates. For every flag a site mechanic sets (a
 * lever's `setFlag` or `toggleFlag`, a plate's or an ordered sequence's `flag`) the solver compares the search with
 * the flag held off (`forbid`) against the full search, and fails (check S6):
 *
 * - **gates nothing**: holding the flag off loses no chest, boss, anchor or way out, and no cell beyond the gate's
 *   own cells;
 * - **bypassed**: one of the flag's gates still has every reachable side reachable with the flag held off. A gate is
 *   a group of cells (4-connected) that the flag makes walkable (a patch, a key-item gate on the flag) or a
 *   transition that needs the flag, and its sides are its walkable neighbours outside the group; a door whose
 *   `reachNeeds` holds the flag is a gate whose far side is its arrival. CS-2: a transition into another of the
 *   site's maps (a well, a hole) is a doorway, not a passage: its near side is always reached, so its side is its
 *   arrival (likewise a cell group holding such a transition).
 *
 * A flag listed in the site's `shortcuts` gates nothing by design and is not checked.
 */
import { canEnter, type FieldState } from '../systems/fieldRules.js';
import { SITE_FLAG } from '../core/GameFlags.js';
import type { MapData } from '../types/index.js';
import { DIRS, doorStarts, SiteGraph, type SiteSolverInput } from './siteGraph.js';

/** The flags the site's mechanics set (levers, toggles, plates and sequences). */
export function mechanicFlags(maps: ReadonlyMap<string, MapData>): string[] {
  const out = new Set<string>();
  for (const m of maps.values()) {
    for (const c of m.inspect ?? []) for (const f of [c.setFlag, c.toggleFlag]) if (f && SITE_FLAG.test(f)) out.add(f);
    for (const s of m.sequences ?? []) if (SITE_FLAG.test(s.flag)) out.add(s.flag);
  }
  return [...out].sort();
}

const cellKey = (map: string, x: number, y: number): string => `${map}:${x},${y}`;

/** The cells of `map` that `flag` opens: enterable on foot with it, not without (the other flags as `held`). */
function openedCells(map: MapData, flag: string, held: ReadonlySet<string>, items: ReadonlySet<string>): Array<[number, number]> {
  const state = (flags: Set<string>): FieldState => ({ flags, items, mode: 'walking', vehicles: [] });
  const as = new Set([flag, ...(map.timers ?? []).filter((t) => t.startFlag === flag).map((t) => t.litFlag)]);   // CS-6: a lit flame
  const on = state(new Set([...held, ...as]));
  const off = state(new Set([...held].filter((f) => !as.has(f))));
  const cand = new Map<string, [number, number]>();
  for (const p of map.patches ?? []) if (as.has(p.flag)) for (const [x, y] of p.cells) cand.set(`${x},${y}`, [x, y]);
  for (const g of map.keyItemGates ?? []) {
    if ((g.requiredFlag && as.has(g.requiredFlag)) || (g.requiredFlags ?? []).some((f) => as.has(f))) cand.set(`${g.x},${g.y}`, [g.x, g.y]);
  }
  return [...cand.values()].filter(([x, y]) => canEnter(map, { x, y }, 'walking', on) && !canEnter(map, { x, y }, 'walking', off));
}

/** 4-connected groups of cells. */
function groups(cells: Array<[number, number]>): Array<Array<[number, number]>> {
  const left = new Map(cells.map((c) => [`${c[0]},${c[1]}`, c]));
  const out: Array<Array<[number, number]>> = [];
  for (const [k, c] of [...left]) {
    if (!left.has(k)) continue;
    left.delete(k);
    const g: Array<[number, number]> = [c];
    for (let i = 0; i < g.length; i++) {
      for (const [dx, dy] of DIRS) {
        const nk = `${g[i][0] + dx},${g[i][1] + dy}`;
        const n = left.get(nk);
        if (n) { left.delete(nk); g.push(n); }
      }
    }
    out.push(g);
  }
  return out;
}

/** CS-3 (M5, rule 4): every rail line but a return line (`back`) is needed: with it never running, its far end (the
 *  arrival of a transition on its last cell, else that cell) is lost, or a state is left with no way out (the Gloam's
 *  chute, the gallery's one way off: its far end, the passage, is reached on foot from the door). A line whose far
 *  end is reached on foot with every way out kept (a trestle with a deck) makes the ride pointless. */
export function linesNeeded(input: SiteSolverInput, full: SiteGraph): string[] {
  const out: string[] = [];
  const starts = doorStarts(input).flatMap((d) => (d.state ? [d.state] : []));
  for (const m of input.maps.values()) {
    for (const c of m.conveyors ?? []) {
      if (c.back || !full.reached.has(`line:${c.id}`)) continue;
      const [ex, ey] = c.path[c.path.length - 1];
      const t = m.transitions.find((u) => u.x === ex && u.y === ey && input.maps.has(u.targetMap));
      const e = t?.targetEntrance !== undefined ? input.maps.get(t.targetMap)?.entrances?.[t.targetEntrance] : undefined;
      const far = t && e ? cellKey(t.targetMap, e[0], e[1]) : cellKey(m.id, ex, ey);
      const probe = new SiteGraph({ ...input, noLines: new Set([c.id]) });
      probe.explore(starts);
      const good = probe.good();
      if (probe.cells().has(far) && [...probe.nodes.keys()].every((k) => good.has(k))) out.push(`line ${c.id} on ${m.id} is bypassed (its far end ${far} is reached without riding it)`);
    }
  }
  return out;
}

/** S6 for one site: the failures (empty when every mechanic's flag is a real gate). */
export function s6(input: SiteSolverInput, full: SiteGraph): string[] {
  const out: string[] = [];
  const shortcuts = new Set(input.site.shortcuts ?? []);
  const onCells = full.cells();
  const starts = doorStarts(input);
  const allFlags = new Set([...input.flags, ...mechanicFlags(input.maps)]);
  for (const f of mechanicFlags(input.maps)) {
    if (shortcuts.has(f)) continue;
    const probe = new SiteGraph({ ...input, forbid: new Set([f]) });
    probe.explore(starts.flatMap((d) => (d.state && !d.state.flags.includes(f) ? [d.state] : [])));
    const offCells = probe.cells();
    const gates: Array<{ name: string; cells: Set<string>; sides: string[] }> = [];
    for (const m of input.maps.values()) {
      /** The arrival cell of a transition into another site map (a doorway down), or null. */
      const arrival = (x: number, y: number): string | null => {
        const t = m.transitions.find((u) => u.x === x && u.y === y && u.targetMap !== m.id && input.maps.has(u.targetMap));
        const e = t?.targetEntrance !== undefined ? input.maps.get(t.targetMap)?.entrances?.[t.targetEntrance] : undefined;
        return t && e ? cellKey(t.targetMap, e[0], e[1]) : null;
      };
      for (const g of groups(openedCells(m, f, allFlags, new Set(input.items)))) {
        const own = new Set(g.map(([x, y]) => cellKey(m.id, x, y)));
        const doorways = g.map(([x, y]) => arrival(x, y)).filter((c): c is string => c !== null);
        const sides = doorways.length ? doorways
          // CS-6: a doorway beside the gate (the Oasis's true door) stands for its arrival
          : g.flatMap(([x, y]) => DIRS.map(([dx, dy]) => arrival(x + dx, y + dy) ?? cellKey(m.id, x + dx, y + dy))).filter((c) => !own.has(c) && onCells.has(c));
        gates.push({ name: `${m.id} (${g[0][0]},${g[0][1]})`, cells: own, sides: [...new Set(sides)] });
      }
      for (const c of m.conveyors ?? []) {        // CS-3: a line that needs the flag (the points) is a gate to its far end
        if (c.requiredFlag !== f) continue;
        const [ex, ey] = c.path[c.path.length - 1];
        gates.push({ name: `${m.id} line ${c.id}`, cells: new Set(), sides: [arrival(ex, ey) ?? cellKey(m.id, ex, ey)] });
      }
      for (const t of m.transitions) {
        const as = new Set([f, ...(m.timers ?? []).filter((u) => u.startFlag === f).map((u) => u.litFlag)]);   // CS-6
        if (!(t.requiredFlag && as.has(t.requiredFlag)) && !(t.requiredFlags ?? []).some((r) => as.has(r))) continue;
        const far = arrival(t.x, t.y);
        const sides = far ? [far] : DIRS.map(([dx, dy]) => cellKey(m.id, t.x + dx, t.y + dy)).filter((c) => onCells.has(c));
        gates.push({ name: `${m.id} transition (${t.x},${t.y})`, cells: new Set([cellKey(m.id, t.x, t.y)]), sides });
      }
    }
    input.site.doors.forEach((d) => {
      const e = input.maps.get(d.target)?.entrances?.[d.targetEntrance];
      if (e && (d.reachNeeds ?? []).includes(f)) gates.push({ name: `door ${d.map}:${d.entrance}`, cells: new Set(), sides: [cellKey(d.target, e[0], e[1])] });
    });
    const gateCells = new Set(gates.flatMap((g) => [...g.cells]));
    const lostCells = [...onCells].filter((c) => !offCells.has(c) && !gateCells.has(c));
    const lostTargets = [...full.reached].filter((t) => !probe.reached.has(t));
    if (!lostCells.length && !lostTargets.length) {
      out.push(`${f} gates nothing (no cell, chest, boss or way out is lost with it held off)`);
      continue;
    }
    for (const g of gates) {
      if (g.sides.length && g.sides.every((c) => offCells.has(c))) out.push(`${f}: the gate at ${g.name} is bypassed (every side is reached with ${f} held off)`);
    }
  }
  return out;
}
