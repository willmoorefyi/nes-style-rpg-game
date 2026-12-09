/**
 * CS-3 (site 10, the Melmond Undercroft; index Q4, approved 2026-12-08): the rot mist's slow drift, pure (no PixiJS).
 * Over each mist cell, in the baked art's px (48 a cell), a few long wisps drift east by one art px a frame and bob a
 * px up and down on a slower beat; each wisp is a checker-dithered streak (every other px, binary alpha), so the bank
 * reads as moving gas over the baked mist, not a grey wall. The pattern repeats every cell across and every two cells
 * down, so neighbouring cells join whatever their position. It loops in `MIST_FRAMES` frames of `MIST_FRAME_MS`.
 */
export const MIST_FRAMES = 48;
export const MIST_FRAME_MS = 150;
const CELL = 48;

/** A wisp: its art-px row, start column, length, height (rows) and colour index (0 light, 1 dark). */
export type Wisp = readonly [number, number, number, number, 0 | 1];

/** The wisps of a cell row of parity `v`, before they drift. */
export const WISPS: readonly (readonly Wisp[])[] = [
  [[5, 4, 22, 2, 0], [16, 30, 16, 2, 1], [27, 12, 26, 3, 0], [38, 36, 18, 2, 1]],
  [[9, 26, 20, 2, 1], [20, 2, 24, 3, 0], [31, 34, 14, 2, 1], [42, 16, 22, 2, 0]],
];

export function mistFrame(ms: number): number {
  return Math.floor(ms / MIST_FRAME_MS) % MIST_FRAMES;
}

/** The px (x, y, colour) of row parity `v` at frame `f`: each wisp moved east by f (wrapped in the cell) and bobbed
 *  by a px on a 16-frame beat, every other px of it kept (a checker on the cell's own px grid). */
export function mistPixels(v: number, f: number): [number, number, 0 | 1][] {
  const out: [number, number, 0 | 1][] = [];
  WISPS[v & 1].forEach(([y0, x0, len, h, c], i) => {
    const bob = Math.floor(((f + i * 5) % 16) / 8);           // 0 for 8 frames, then 1
    for (let dy = 0; dy < h; dy++) {
      const y = (y0 + dy + bob) % CELL;
      for (let k = 0; k < len; k++) {
        const x = (x0 + f + k) % CELL;
        if (((x + y) & 1) === 0) out.push([x, y, c]);
      }
    }
  });
  return out;
}
