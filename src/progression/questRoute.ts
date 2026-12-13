/**
 * Cell routes across maps (the curve model's walk, docs/QUEST_PLAN.md 5.2 (d), and the detour bound of
 * docs/WORLD_PLAN.md 6.1 step 6): a breadth-first search over (map, cell, mode) by `fieldStep`, with the transitions
 * it takes and the component exits of questExits.ts (docks, banks, landings, boarding, EXIT). A step onto a scripted
 * encounter or a permanent gate's cell is not taken (those are events), as in `cellPath`.
 */
import { stepTo } from '../systems/worldWrap.js';
import { fieldStep } from '../systems/fieldRules.js';
import type { FieldMode } from '../types/index.js';
import type { QuestPlace, QuestState } from './questTypes.js';
import { arrivalOf } from './questCatalog.js';
import type { PlaceComponent, PlaceExit } from './questPlaces.js';
import type { QuestModel } from './questSearch.js';

const DIRS: ReadonlyArray<readonly [number, number]> = [[0, 1], [0, -1], [-1, 0], [1, 0]];
const ROUTE_EXITS = new Set(['dock', 'bank', 'land', 'board', 'exit']);

export const placeKey = (p: QuestPlace): string => `${p.map}|${p.x},${p.y}|${p.mode}`;

export interface RouteOptions {
  /** Modes the route may use (default: every mode). */
  modes?: ReadonlySet<FieldMode>;
  /** Give up past this many nodes. */
  maxNodes?: number;
  /** Allow the EXIT spell's edge (default true). */
  exitSpell?: boolean;
}

/** The exits of a component by their `from` cell (cached per component and state signature). */
function exitIndex(model: QuestModel, comp: PlaceComponent, state: QuestState,
  cache: Map<PlaceComponent, Map<number, PlaceExit[]>>, w: number): Map<number, PlaceExit[]> {
  // TS2-3: by the component object (a route's state, its vehicles included, is one state for the whole search, and
  // a component key names one component object), not by a key string built per cell
  let idx = cache.get(comp);
  if (!idx) {
    idx = new Map();
    for (const ex of model.places.exitsOf(comp, state)) {
      if (!ROUTE_EXITS.has(ex.kind)) continue;
      const c = ex.from.y * w + ex.from.x;
      const list = idx.get(c) ?? [];
      list.push(ex);
      idx.set(c, list);
    }
    cache.set(comp, idx);
  }
  return idx;
}

/**
 * A shortest route from `from` to any place `goal` accepts, in `state` (its flags, items and parked vehicles do
 * not change on the way). Returns the places stepped on (without `from`), or null.
 */
export function route(model: QuestModel, from: QuestPlace, goal: (p: QuestPlace) => boolean, state: QuestState,
  opts: RouteOptions = {}): QuestPlace[] | null {
  const { world } = model;
  const max = opts.maxNodes ?? 400000;
  // TS2-3: the visited set and the parents by node index (a cell grid per map and mode; a place off its map's grid
  // by its key string), not by a key string per step; the queue, its order and so the route are as before
  const queue: QuestPlace[] = [];
  const parent: number[] = [];
  const cache = new Map<PlaceComponent, Map<number, PlaceExit[]>>();
  const grids = new Map<string, Int32Array | null>();
  const offGrid = new Map<string, number>();
  /** The node index + 1 slot of a place (0: not seen), as [array, index]. */
  const slotOf = (p: QuestPlace): [Int32Array, number] | null => {
    const gk = `${p.map}|${p.mode}`;
    let g = grids.get(gk);
    if (g === undefined) {
      const m = world.maps.get(p.map);
      grids.set(gk, g = m ? new Int32Array(m.width * m.height) : null);
    }
    const m = g ? world.maps.get(p.map)! : null;
    if (!g || !m || !Number.isInteger(p.x) || !Number.isInteger(p.y) || p.x < 0 || p.y < 0 || p.x >= m.width || p.y >= m.height) return null;
    return [g, p.y * m.width + p.x];
  };
  const seen = (p: QuestPlace): boolean => {
    const sl = slotOf(p);
    return sl ? sl[0][sl[1]] !== 0 : offGrid.has(placeKey(p));
  };
  const mark = (p: QuestPlace, i: number): void => {
    const sl = slotOf(p);
    if (sl) sl[0][sl[1]] = i + 1; else offGrid.set(placeKey(p), i);
  };
  queue.push(from);
  parent.push(-1);
  mark(from, 0);
  const push = (p: QuestPlace, from: number): boolean => {
    if (opts.modes && !opts.modes.has(p.mode)) return false;
    if (seen(p)) return false;
    mark(p, queue.length);
    queue.push(p);
    parent.push(from);
    return goal(p);
  };
  const unwind = (i: number): QuestPlace[] => {
    const out: QuestPlace[] = [];
    for (let c = i; c > 0; c = parent[c]) out.push(queue[c]);
    return out.reverse();
  };
  if (goal(from)) return [];
  for (let qi = 0; qi < queue.length && qi < max; qi++) {
    const p = queue[qi];
    const map = world.maps.get(p.map);
    if (!map) continue;
    const fs = { flags: state.flags, items: state.items, vehicles: state.vehicles, mode: p.mode };
    for (const [dx, dy] of DIRS) {
      const to = stepTo(map, p, dx, dy); // WR: across the seam on a wrapped map
      if (!to) continue;
      const r = fieldStep(map, p, to, fs);
      if (!r.ok || r.encounter || r.setFlags.length) continue;
      let next: QuestPlace = { map: p.map, ...to, mode: r.mode };
      if (r.transition) {
        if (p.mode === 'airship') continue;
        const a = arrivalOf(world, r.transition);
        if (!a) continue;
        next = a;
      }
      if (push(next, qi)) return unwind(queue.length - 1);
    }
    const comp = model.places.component(p, state);
    if (!comp) continue;
    for (const ex of exitIndex(model, comp, state, cache, map.width).get(p.y * map.width + p.x) ?? []) {
      if (ex.kind === 'exit' && opts.exitSpell === false) continue;
      if (push(ex.to, qi)) return unwind(queue.length - 1);
    }
  }
  return null;
}

/** A route to one place (`mode` included). */
export function routeTo(model: QuestModel, from: QuestPlace, to: QuestPlace, state: QuestState,
  opts?: RouteOptions): QuestPlace[] | null {
  const k = placeKey(to);
  return route(model, from, (p) => placeKey(p) === k, state, opts);
}
