/**
 * The save fix of pass S1 (docs/STEPS_FF1_PLAN.md 5.7, D-S7): S1-3 moved the world map to FF1's scale and offsets, so a
 * save of an earlier version (v1-v5 that was not reset) cannot keep its world-map cells. Pure, no I/O: `LoadScene`
 * loads the world map, the pre-S1 places (`assets/data/pre-s1-sites.yaml`, `PRE_S1_SITES_PATH`) and the map the save
 * is in (`loadRevalidate.ts`) and calls `revalidateSteps`; then the NW2 rules (`revalidateNw2`) check the relocated
 * save on the new world as a safety net (a stranded party still resets to Cornelia, D-NW8).
 * - **On the world map:** the party goes to the new arrival of the pre-S1 entrance nearest its cell (torus distance),
 *   on foot; a ridden ship or airship is parked at the party's old cell first (and moved as a parked vehicle).
 * - **Inside a map:** the party keeps its cell when it is reachable from one of the map's entrances on foot with the
 *   save's flags and items (fieldRules.canEnter: closed gates and present NPCs block); else it goes to `arrival` (else
 *   the map's first entrance).
 * - **Parked vehicles on the world map:** a ship goes to the new dock with the id of the pre-S1 dock nearest its cell;
 *   an airship to the new landing spot nearest the new arrival of the pre-S1 entrance nearest its cell (none: the
 *   reset's `a1_s_airship`); a spawned canoe is dropped (the canoe is an item). Spot vehicles are kept as they are.
 */
import type { FieldMode, MapData, ParkedVehicle, VehicleState } from '../types/index.js';
import { canEnter } from './fieldRules.js';
import { NW2_SAVE_VERSION, RESET_MAP, RESET_SPOTS } from './worldReset.js';

/** Saves before this version predate S1-3's world (FF1's scale). */
export const STEPS_SAVE_VERSION = NW2_SAVE_VERSION + 1;
/** The pre-S1 places, read once by the loader. */
export const PRE_S1_SITES_PATH = 'assets/data/pre-s1-sites.yaml';
/** The line the field shows once after a relocation. */
export const STEPS_NOTICE = 'The world has changed.';

type Pt = [number, number];
export interface PreS1Sites {
  entrances: Record<string, Pt>;
  docks: Record<string, Pt>;
  landings: Record<string, Pt>;
}

export interface StepsPlace {
  map: string;
  x: number;
  y: number;
  mode: FieldMode;
  flags: ReadonlySet<string>;
  items: ReadonlySet<string>;
  vehicles: readonly ParkedVehicle[];
}

export interface StepsWorld {
  overworld: MapData;
  sites: PreS1Sites;
  /** The map the save is in when it is not the world map (null: missing, the cell is kept). */
  inside: MapData | null;
}

export interface StepsResult {
  map: string;
  x: number;
  y: number;
  mode: FieldMode;
  vehicles: ParkedVehicle[];
  /** One line per rule that changed something, for the console (empty: nothing moved). */
  changes: string[];
}

/** A save of an earlier version than S1-3's world (none: a fresh save, which stores `STEPS_SAVE_VERSION`). */
export function isPreSteps(data: { version?: unknown }): boolean {
  return !(typeof data.version === 'number' && data.version >= STEPS_SAVE_VERSION);
}

/** The torus distance on a world of `w` x `h` cells (a flat map: plain Manhattan). */
function torus(a: Pt, b: Pt, w: number, h: number, wrap: boolean): number {
  const dx = Math.abs(a[0] - b[0]);
  const dy = Math.abs(a[1] - b[1]);
  return wrap ? Math.min(dx, w - dx) + Math.min(dy, h - dy) : dx + dy;
}

/** The key of `table` whose cell is nearest `at` (ties: the first in the table's order), or null. */
function nearestKey(table: Record<string, Pt>, at: Pt, w: number, h: number, wrap: boolean,
  only?: (k: string) => boolean): string | null {
  let best: string | null = null;
  let bd = Infinity;
  for (const [k, c] of Object.entries(table)) {
    if (only && !only(k)) continue;
    const d = torus(c, at, w, h, wrap);
    if (d < bd) { best = k; bd = d; }
  }
  return best;
}

/** Whether `at` is reachable on foot from one of the map's entrances (the save's flags and items). */
function reachable(map: MapData, at: Pt, flags: ReadonlySet<string>, items: ReadonlySet<string>): boolean {
  const st = { flags, items, mode: 'walking' as FieldMode, vehicles: [] };
  const seen = new Set<number>();
  const q: Pt[] = Object.values(map.entrances ?? {}).filter((c) => canEnter(map, { x: c[0], y: c[1] }, 'walking', st));
  q.forEach((c) => seen.add(c[1] * map.width + c[0]));
  while (q.length) {
    const [x, y] = q.pop()!;
    if (x === at[0] && y === at[1]) return true;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const n: Pt = [x + dx, y + dy];
      const k = n[1] * map.width + n[0];
      if (n[0] < 0 || n[1] < 0 || n[0] >= map.width || n[1] >= map.height || seen.has(k)) continue;
      if (!canEnter(map, { x: n[0], y: n[1] }, 'walking', st)) continue;
      seen.add(k);
      q.push(n);
    }
  }
  return false;
}

/** The pure relocation of one pre-S1 save onto S1-3's world (the rules above). The input is not changed. */
export function revalidateSteps(save: StepsPlace, world: StepsWorld): StepsResult {
  const ow = world.overworld;
  const { sites } = world;
  const wrap = !!(ow as { wrap?: boolean }).wrap;
  const w = ow.width;
  const h = ow.height;
  const changes: string[] = [];
  const arrival = (e: string | null): Pt | null => (e ? ow.entrances?.[e] ?? null : null);
  const nearestEntrance = (c: Pt): string | null =>
    nearestKey(sites.entrances, c, w, h, wrap, (k) => !!ow.entrances?.[k]);
  let place = { map: save.map, x: save.x, y: save.y, mode: save.mode };

  if (save.map === RESET_MAP) {
    const e = nearestEntrance([save.x, save.y]);
    const to = arrival(e);
    if (to) {
      changes.push(`world map (${save.x},${save.y}) -> ${e} (${to[0]},${to[1]})`);
      place = { map: RESET_MAP, x: to[0], y: to[1], mode: 'walking' };
    }
  } else if (world.inside && !reachable(world.inside, [save.x, save.y], save.flags, save.items)) {
    const ents = world.inside.entrances ?? {};
    const to = ents.arrival ?? Object.values(ents)[0];
    if (to) {
      changes.push(`${save.map} (${save.x},${save.y}) is cut off -> (${to[0]},${to[1]})`);
      place = { map: save.map, x: to[0], y: to[1], mode: 'walking' };
    }
  }

  // the ridden ship or airship is parked where the party was (then moved by the vehicle rules below)
  const ridden: ParkedVehicle[] = save.map === RESET_MAP && (save.mode === 'ship' || save.mode === 'airship')
    ? [{ type: save.mode, map: RESET_MAP, x: save.x, y: save.y }] : [];
  if (ridden.length) changes.push(`the ridden ${save.mode} parked`);
  const vehicles: ParkedVehicle[] = [];
  for (const v of [...save.vehicles, ...ridden]) {
    if (v.map !== RESET_MAP || !('x' in v)) { vehicles.push(v); continue; }
    const cell = v as VehicleState;
    if (cell.type === 'canoe') { changes.push(`a parked canoe at (${cell.x},${cell.y}) dropped`); continue; }
    if (cell.type === 'ship') {
      const id = nearestKey(sites.docks, [cell.x, cell.y], w, h, wrap, (k) => !!ow.docks?.some((d) => d.id === k));
      const d = ow.docks?.find((x) => x.id === id);
      if (d) {
        vehicles.push({ ...cell, x: d.x, y: d.y });
        changes.push(`ship (${cell.x},${cell.y}) -> dock ${id} (${d.x},${d.y})`);
        continue;
      }
    }
    if (cell.type === 'airship') {
      const near = arrival(nearestEntrance([cell.x, cell.y]));
      const lands = Object.entries(ow.spots ?? {}).filter(([, s]) => s.kind === 'landing')
        .map(([k, s]) => [k, s.at] as [string, Pt]);
      const best = near ? lands.reduce<[string, Pt] | null>((b, l) =>
        (!b || torus(l[1], near, w, h, wrap) < torus(b[1], near, w, h, wrap) ? l : b), null) : null;
      const reset = ow.spots?.[RESET_SPOTS.find((r) => r.type === 'airship')!.at]?.at;
      const to = best?.[1] ?? reset;
      if (to) {
        vehicles.push({ ...cell, x: to[0], y: to[1] });
        changes.push(`airship (${cell.x},${cell.y}) -> ${best?.[0] ?? 'a1_s_airship'} (${to[0]},${to[1]})`);
        continue;
      }
    }
    vehicles.push(cell);
  }
  return { ...place, vehicles, changes };
}
