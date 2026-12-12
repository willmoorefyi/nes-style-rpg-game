/**
 * CS-2 fix2 (the user's playtest round 3, item 9; lesson L28 of docs/CLASSIC_SITES_PLAN.md 18): the motion of the water
 * on the site maps, pure (no PixiJS). Two layers over each water cell, in the baked art's px (48 a cell):
 * - ripple lines: short 1 px dashes that drift east one art px a frame; the pattern repeats every cell (48 px) across
 *   and every two cells down, so neighbouring cells join seamlessly whatever their position;
 * - glints: a few 1-2 px sparkles that each show for three frames, on a schedule offset per cell so the lake twinkles
 *   unevenly.
 * Both loop in `WATER_FRAMES` frames of `WATER_FRAME_MS`.
 */
export const WATER_FRAMES = 48;
export const WATER_FRAME_MS = 90;
const CELL = 48;

/** A dash: its art-px row, start column and length. */
export type Dash = readonly [number, number, number];

/** The ripple dashes of a cell row of parity `v` (0 / 1), before they drift. */
export const RIPPLES: readonly (readonly Dash[])[] = [
  [[7, 3, 6], [19, 27, 5], [31, 12, 7], [43, 38, 4]],
  [[3, 33, 5], [15, 9, 7], [27, 41, 6], [39, 20, 5]],
];

/** A glint: its art px (x, y), its width and the frame it shows from (for three frames). */
export type Glint = readonly [number, number, number, number];
export const GLINTS: readonly Glint[] = [[9, 12, 2, 0], [34, 6, 1, 7], [22, 30, 2, 15], [41, 24, 1, 22], [5, 40, 2, 30], [28, 44, 1, 38]];

/** The frame shown at `ms`. */
export function waterFrame(ms: number): number {
  return Math.floor(ms / WATER_FRAME_MS) % WATER_FRAMES;
}

/** A cell's glint schedule offset (frames), so cells twinkle out of step. */
export function glintOffset(x: number, y: number): number {
  return (x * 17 + y * 31) % WATER_FRAMES;
}

/** The ripple runs (x, y, len) of row parity `v` at frame `f`, each wrapped inside the cell. */
export function rippleRuns(v: number, f: number): [number, number, number][] {
  const out: [number, number, number][] = [];
  for (const [y, x0, len] of RIPPLES[v & 1]) {
    const x = (x0 + f) % CELL;
    const first = Math.min(len, CELL - x);
    out.push([x, y, first]);
    if (first < len) out.push([0, y, len - first]);
  }
  return out;
}

/** The glints (x, y, w) showing at frame `f` of a cell's own schedule. */
export function glintRuns(f: number): [number, number, number][] {
  return GLINTS.filter(([, , , t]) => (f - t + WATER_FRAMES) % WATER_FRAMES < 3).map(([x, y, w]) => [x, y, w]);
}

/** The water cells of a map's `water.rows` ([y, x0, x1] inclusive runs). */
export function waterCells(rows: readonly (readonly [number, number, number])[]): [number, number][] {
  return rows.flatMap(([y, x0, x1]) => Array.from({ length: x1 - x0 + 1 }, (_, i) => [x0 + i, y] as [number, number]));
}

/** CS-3 (M6): the cells of `water` that are wet with `has` flags: the base cells, then each patch in order (a set
 *  patch makes its cells wet or dry; the last set one wins), as `x,y` keys. */
export function wetCells(water: { rows: readonly (readonly [number, number, number])[];
  patches?: readonly { flag: string; rows: readonly (readonly [number, number, number])[]; wet: boolean }[] },
has: (flag: string) => boolean): Set<string> {
  const out = new Set(waterCells(water.rows).map(([x, y]) => `${x},${y}`));
  for (const p of water.patches ?? []) {
    if (!has(p.flag)) continue;
    for (const [x, y] of waterCells(p.rows)) (p.wet ? out.add(`${x},${y}`) : out.delete(`${x},${y}`));
  }
  return out;
}

/** Every cell that is ever wet (the base cells and every wet patch's), as `[x, y]`. */
export function everWetCells(water: { rows: readonly (readonly [number, number, number])[];
  patches?: readonly { rows: readonly (readonly [number, number, number])[]; wet: boolean }[] }): [number, number][] {
  const seen = new Set<string>();
  const out: [number, number][] = [];
  for (const rows of [water.rows, ...(water.patches ?? []).filter((p) => p.wet).map((p) => p.rows)]) {
    for (const [x, y] of waterCells(rows)) if (!seen.has(`${x},${y}`)) { seen.add(`${x},${y}`); out.push([x, y]); }
  }
  return out;
}

/** T0 (CS-L207): a shimmer's motion (the water's below; the lava's, lava/lavaMotion.ts): its loop, the moving lines
 *  of a cell row of parity v at frame f, the specks at frame f of a cell's own schedule, and that schedule's offset. */
export interface ShimmerMotion {
  frames: number;
  frameMs: number;
  /** The bitmap cache's key, distinct per motion. */
  key: string;
  lines(v: number, f: number): [number, number, number][];
  specks(f: number): [number, number, number][];
  offset(x: number, y: number): number;
}

export const WATER_MOTION: ShimmerMotion = {
  frames: WATER_FRAMES, frameMs: WATER_FRAME_MS, key: 'water',
  lines: rippleRuns, specks: glintRuns, offset: glintOffset,
};
