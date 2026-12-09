/**
 * CS-3 (docs/CLASSIC_SITES_PLAN.md 3.1 M5, the wave's engine work CS-3-M): the rail lines and the wardens' blinks of
 * the Classic sites, pure (no PixiJS). The scene (`FieldSites.ts`) and the site solver (`src/sites/siteGraph.ts`) call
 * the same functions; the progression verifier never reaches them (site maps are skipped, plan 4.1).
 *
 * - A rail line (`MapData.conveyors`) is boarded by stepping onto its first cell, the parked cart's. Several lines
 *   may start on one cell (the points): the first whose `requiredFlag` holds is taken. The party rides every later
 *   cell in order, whether walking could enter it or not (a trestle over a chasm, a line over a clay sink); a
 *   transition on the path ends the ride there and is taken (an incline down to the next level).
 * - A blink (`MapData.blinks`) is a warden's eyes on real time (D-CS6: in memory only): shut, a flicker, open.
 */
import { flagsMet } from './fieldRulesNpc.js';
import type { MapBlink, MapConveyor, MapData, MapTransition } from '../types/index.js';

type Cell = { x: number; y: number };

/** A ride: the line boarded, the cells ridden after the boarding cell (its last the cell the party steps out on, or
 *  the transition's), and the transition that ends it, if any. */
export interface Ride {
  line: MapConveyor;
  cells: Cell[];
  transition?: MapTransition;
}

/** The lines that start on a cell, in list order. */
export function linesAt(map: Pick<MapData, 'conveyors'>, cell: Cell): MapConveyor[] {
  return (map.conveyors ?? []).filter((c) => c.path[0][0] === cell.x && c.path[0][1] === cell.y);
}

/** The ride a step onto `cell` boards with `flags` held: the first line starting there whose `requiredFlag` holds;
 *  null when none does (or no line starts there). */
export function rideAt(map: Pick<MapData, 'conveyors' | 'transitions'>, cell: Cell, flags: ReadonlySet<string>): Ride | null {
  const line = linesAt(map, cell).find((c) => !c.requiredFlag || flags.has(c.requiredFlag));
  if (!line) return null;
  const cells: Cell[] = [];
  for (const [x, y] of line.path.slice(1)) {
    cells.push({ x, y });
    const transition = map.transitions.find((t) => t.x === x && t.y === y && flagsMet(t, flags));
    if (transition) return { line, cells, transition };
  }
  return { line, cells };
}

/** Every cell of every line but its last (the cells where a step never rolls a random battle: the boarding cell and
 *  the ride; the roll comes once, at the ride's end). */
export function rideCells(map: Pick<MapData, 'conveyors'>): Set<string> {
  const out = new Set<string>();
  for (const c of map.conveyors ?? []) for (const [x, y] of c.path.slice(0, -1)) out.add(`${x},${y}`);
  return out;
}

/** The facing of a ride's step from `a` to the 4-neighbour `b` (the cart sprite's: east-west or north-south). */
export function rideAxis(a: Cell, b: Cell): 'ew' | 'ns' {
  return a.y === b.y ? 'ew' : 'ns';
}

/** A blink's state at `ms` of real time: `open` (the gaze hurts, the glare shows) and `eyes` (the warden's eyes drawn
 *  open: while open, and on the first and third quarters of the flicker that ends the shut time). */
export function blinkState(b: MapBlink, ms: number): { open: boolean; eyes: boolean } {
  const period = b.openMs + b.shutMs;
  const t = (((ms + b.phaseMs) % period) + period) % period;
  if (t >= b.shutMs) return { open: true, eyes: true };
  const w = t - (b.shutMs - b.warnMs);
  if (w < 0 || b.warnMs <= 0) return { open: false, eyes: false };
  return { open: false, eyes: Math.floor((w / b.warnMs) * 4) % 2 === 0 };
}

/** The derived flags of a map's blinks at `ms` (each open warden's `flag`, each showing one's `eyesFlag`). */
export function blinkFlags(map: Pick<MapData, 'blinks'>, ms: number): Set<string> {
  const out = new Set<string>();
  for (const b of map.blinks ?? []) {
    const s = blinkState(b, ms);
    if (s.open) out.add(b.flag);
    if (s.eyes) out.add(b.eyesFlag);
  }
  return out;
}

/** Every flag a map's blinks derive (they are never saved and never a gate: the solver and S4 skip them). */
export function blinkFlagNames(map: Pick<MapData, 'blinks'>): string[] {
  return (map.blinks ?? []).flatMap((b) => [b.flag, b.eyesFlag]);
}
