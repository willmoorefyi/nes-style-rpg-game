/**
 * CS-5 (docs/CLASSIC_SITES_PLAN.md 3.1 M5, M9; the ORDEAL wave's engine work): the Stormspire's gusts and the Eyrie's
 * cracking nest floors, pure (no PixiJS). The scene (`FieldSites.ts`) and the site solver (`src/sites/siteGraph.ts`)
 * call the same functions; the progression verifier never reaches them (site maps are skipped, plan 4.1).
 *
 * **Gusts** (M5): `MapData.gusts: [{id, rects, dir, cells, requiredFlag?, calmFlag?}]`. A finished step that ends on
 * a cell of a blowing gust (its `requiredFlag` held, if any, and its `calmFlag` not) drifts the party `cells` cells
 * (1 or 2: playtest fix 4, CS-L180, the wind is a drift, never a long shove) along `dir`, one by one, while the field
 * rules let it enter the next cell (walls, props, chests and NPCs stop it in front). So every step inside a gust is
 * carried downwind: a step with the wind goes two cells, a step across it drifts on the slant, and a step against it
 * is blown straight back (a 1-cell drift returns the party to the cell it left, which it has just stood on): a gust
 * blowing out of a passage is a gate the solver sees (S6) until a wheel shuts its louvre. A key-item gate, a scripted encounter or a crack ahead stops the push in front of it; a transition on the
 * way ends the push there and is taken. A push never chains (its end cell is not a step). A push is one move: its
 * cells roll no random battle, its end cell rolls once (the scene's `FieldSites.encounterFilter`).
 *
 * **Cracks** (M9): `MapData.cracks: [{id, cells, drop: {map, entrance}, flags?}]`, at most 6 crack cells per map. The
 * first step onto a crack cell marks it (the nest creaks; its display flag in `flags`, one per cell, shows the split
 * art); a second step onto a marked cell drops the party to `drop`. The marks live in memory and clear on a new map.
 * Playtest fix 4 (CS-L181): a crack with `once: true` is a floor that gives way at the first step (the Eyrie's rotten
 * bridge, which the route must cross): the step sets its `brokenFlag` (a saved site flag, drawing only: the patch of
 * the hole), shakes the view (`CRACK_SHAKE_MS`), says `text` (else `CRACK_BREAK_TEXT`) and drops the party when the
 * line is read; once broken, a step into the hole drops the party again (`CRACK_HOLE_TEXT`).
 */
import { dueEncounter, fieldStep, gateAt, type FieldState } from './fieldRules.js';
import type { MapData, MapTransition } from '../types/index.js';
import type { GustDir, MapCrack, MapGust } from '../types/sites.js';

export type { GustDir, MapCrack, MapGust };

type Cell = { x: number; y: number };

export const MAX_CRACK_CELLS = 6;
/** CS-L180: the longest drift a gust may carry the party (a step's worth of wind, never a shove). */
export const MAX_GUST_CELLS = 2;
export const CRACK_TEXT = ['The sticks creak and split under your feet!'];
/** CS-L181: a `once` crack giving way, and its hole stepped into again. */
export const CRACK_BREAK_TEXT = ['The rotten sticks give way under you!'];
export const CRACK_HOLE_TEXT = ['You drop through the hole in the nest.'];
/** CS-L181: the jolt of a floor giving way (ms). */
export const CRACK_SHAKE_MS = 450;

export const GUST_STEP: Record<GustDir, Cell> = { up: { x: 0, y: -1 }, down: { x: 0, y: 1 }, left: { x: -1, y: 0 }, right: { x: 1, y: 0 } };

/** A push: the cells blown through (the last is where the party stops, or the transition's), and the transition
 *  that ends it, if any. */
export interface Push {
  cells: Cell[];
  transition?: MapTransition;
  gust: MapGust;
}

const inRect = (c: Cell, [x0, y0, x1, y1]: [number, number, number, number]): boolean =>
  c.x >= x0 && c.x <= x1 && c.y >= y0 && c.y <= y1;

/** Whether a gust blows with `flags` held. */
export function gustBlows(g: MapGust, flags: ReadonlySet<string>): boolean {
  return (!g.requiredFlag || flags.has(g.requiredFlag)) && !(g.calmFlag && flags.has(g.calmFlag));
}

/** The blowing gust at a cell, or null (the first listed wins). */
export function gustAt(map: Pick<MapData, 'gusts'>, c: Cell, flags: ReadonlySet<string>): MapGust | null {
  return (map.gusts ?? []).find((g) => g.rects.some((r) => inRect(c, r)) && gustBlows(g, flags)) ?? null;
}

/** Every gust cell (`x,y`), blowing or not: where a step never rolls a random battle (the push's end rolls). */
export function gustCells(map: Pick<MapData, 'gusts'>): Set<string> {
  const out = new Set<string>();
  for (const g of map.gusts ?? []) {
    for (const [x0, y0, x1, y1] of g.rects) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) out.add(`${x},${y}`);
  }
  return out;
}

/** Whether a cell is a crack cell. */
export function crackAt(map: Pick<MapData, 'cracks'>, c: Cell): MapCrack | null {
  return (map.cracks ?? []).find((k) => k.cells.some(([x, y]) => x === c.x && y === c.y)) ?? null;
}

/** The push a finished step onto `to` starts, with `state` held; null when no blowing gust holds `to` or the party
 *  cannot move on from it. */
export function gustFrom(map: MapData, to: Cell, state: FieldState): Push | null {
  if (!map.gusts?.length || dueEncounter(map, to, state)) return null;
  const gust = gustAt(map, to, state.flags);
  if (!gust) return null;
  const d = GUST_STEP[gust.dir];
  const cells: Cell[] = [];
  let cur = to;
  for (let i = 0; i < gust.cells; i++) {
    const next = { x: cur.x + d.x, y: cur.y + d.y };
    if (gateAt(map, next) || dueEncounter(map, next, state) || crackAt(map, next)) break;
    const r = fieldStep(map, cur, next, state);
    if (!r.ok) break;
    cells.push(next);
    if (r.transition) return { cells, transition: r.transition, gust };
    cur = next;
  }
  return cells.length ? { cells, gust } : null;
}

/** The key of a marked crack cell (in the solver's in-memory progress, and the scene's set). */
export const crackKey = (c: Cell): string => `~crack:${c.x},${c.y}`;

/** A finished step onto `c` with the crack marks `marked` (keys of `crackKey`): the new marks, the display flags to
 *  set, the line to show, and the drop when the cell was already marked. Null when `c` is no crack cell. */
export function crackStep(map: Pick<MapData, 'cracks'>, c: Cell, marked: ReadonlySet<string>, has: (flag: string) => boolean = () => false):
  { marked: Set<string>; showFlags: string[]; lines: string[]; fall?: { map: string; entrance: string }; setFlags?: string[]; shake?: number } | null {
  const k = crackAt(map, c);
  if (!k) return null;
  if (k.once) {                                              // CS-L181: the floor gives way at once
    const broken = k.brokenFlag !== undefined && has(k.brokenFlag);
    return { marked: new Set(marked), showFlags: [], fall: k.drop, setFlags: k.brokenFlag && !broken ? [k.brokenFlag] : [],
      lines: broken ? CRACK_HOLE_TEXT : k.text ?? CRACK_BREAK_TEXT, shake: broken ? undefined : CRACK_SHAKE_MS };
  }
  const key = crackKey(c);
  if (marked.has(key)) return { marked: new Set(marked), showFlags: [], lines: [], fall: k.drop };
  const i = k.cells.findIndex(([x, y]) => x === c.x && y === c.y);
  const flag = k.flags?.[i];
  return { marked: new Set([...marked, key]), showFlags: flag ? [flag] : [], lines: k.text ?? CRACK_TEXT };
}

/** Every display flag of a map's cracks (drawing only, cleared on a new map). */
export function crackFlagNames(map: Pick<MapData, 'cracks'>): string[] {
  return (map.cracks ?? []).flatMap((k) => k.flags ?? []);
}

/** CS-L181: every `brokenFlag` of a map's cracks (saved, but drawing only: the hole's patch; never a gate). */
export function crackBrokenFlags(map: Pick<MapData, 'cracks'>): string[] {
  return (map.cracks ?? []).flatMap((k) => (k.brokenFlag ? [k.brokenFlag] : []));
}
