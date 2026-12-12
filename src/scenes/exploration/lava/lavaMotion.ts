/**
 * Classic pass T0 (CS-L207): the motion of lava (`MapData.lava`, written by the map compiler from the lava cells and
 * the loaded lava texture's own colours), pure (no PixiJS), drawn by the water's shimmer (water/WaterShimmer.ts) with
 * this motion instead of the water's. Two layers over each lava cell, in the baked art's px (48 a cell):
 * - veins: short bright 1 px crust cracks that creep east one art px every frame, slower than the water (a frame is
 *   `LAVA_FRAME_MS`); the pattern repeats every cell across and every two cells down, so neighbours join seamlessly;
 * - bubbles: a few blobs that swell over three frames (1, 2, 3 px) and burst on the fourth, each cell on its own
 *   schedule so the lava seethes unevenly.
 * Both loop in `LAVA_FRAMES` frames; deterministic, whole art px.
 */
import type { ShimmerMotion } from '../water/waterMotion.js';

export const LAVA_FRAMES = 48;
export const LAVA_FRAME_MS = 160;
const CELL = 48;

/** The vein dashes of a cell row of parity `v` (0 / 1): art-px row, start column, length. */
export const VEINS: readonly (readonly (readonly [number, number, number])[])[] = [
  [[5, 8, 9], [17, 30, 7], [29, 2, 10], [41, 22, 8]],
  [[11, 36, 8], [23, 14, 9], [35, 40, 6], [46, 4, 7]],
];

/** A bubble: its centre art px (x, y) and the frame it starts swelling at. */
export const BUBBLES: readonly (readonly [number, number, number])[] = [[12, 10, 0], [36, 20, 13], [20, 38, 27], [42, 42, 37]];

export function lavaFrame(ms: number): number {
  return Math.floor(ms / LAVA_FRAME_MS) % LAVA_FRAMES;
}

export function bubbleOffset(x: number, y: number): number {
  return (x * 23 + y * 13) % LAVA_FRAMES;
}

/** The vein runs (x, y, len) of row parity `v` at frame `f`, each wrapped inside the cell. */
export function veinRuns(v: number, f: number): [number, number, number][] {
  const out: [number, number, number][] = [];
  for (const [y, x0, len] of VEINS[v & 1]) {
    const x = (x0 + f) % CELL;
    const first = Math.min(len, CELL - x);
    out.push([x, y, first]);
    if (first < len) out.push([0, y, len - first]);
  }
  return out;
}

/** The bubble runs (x, y, w: one row of a blob each) showing at frame `f` of a cell's own schedule. */
export function bubbleRuns(f: number): [number, number, number][] {
  const out: [number, number, number][] = [];
  for (const [cx, cy, t] of BUBBLES) {
    const age = (f - t + LAVA_FRAMES) % LAVA_FRAMES;
    if (age > 3) continue;
    if (age === 3) {                                      // the burst: two specks either side of the centre
      out.push([cx - 2, cy - 1, 1], [cx + 2, cy - 1, 1]);
      continue;
    }
    const r = age;                                        // 0, 1, 2: a 1, 3, 5 px wide blob
    for (let dy = -r; dy <= r; dy++) {
      const w = 2 * (r - Math.abs(dy)) + 1;
      out.push([cx - (w >> 1), cy + dy, w]);
    }
  }
  return out;
}

export const LAVA_MOTION: ShimmerMotion = {
  frames: LAVA_FRAMES, frameMs: LAVA_FRAME_MS, key: 'lava',
  lines: veinRuns, specks: bubbleRuns, offset: bubbleOffset,
};
