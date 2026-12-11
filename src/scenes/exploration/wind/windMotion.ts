/**
 * Playtest fix 4 (cs-r4-mech, CS-L180; the user's round-4 playtest of the Stormspire: "we really need something that
 * is animated and captures wind motion, not just static stripe sprites"): the motion of a blowing gust (M5,
 * `MapData.gusts`), pure (no PixiJS). Over each gust cell, in the baked art's px (48 a cell), drawn in the frame of a
 * wind blowing east and turned to the gust's way:
 * - streaks: wind lines whose bright head (5 px long, 2 thick) races downwind `STREAK_SPEED` art px a frame, growing out of nothing and
 *   thinning away again over their life (`STREAK_LIFE` frames), a dithered tail behind the head;
 * - motes: spray and grit (2 px flecks) carried at half the speed and bobbing a px or two across the wind.
 * The pattern repeats every cell along the wind (a streak leaving a cell enters the next) and every three cells
 * across it, so the cells of a gust join whatever their position. It loops in `WIND_FRAMES` frames of
 * `WIND_FRAME_MS`. Colours are 15-bit (`WIND_COLORS`), alpha binary.
 */
import type { GustDir, MapGust } from '../../../types/sites.js';

export const WIND_FRAMES = 16;
export const WIND_FRAME_MS = 45;
export const STREAK_SPEED = 6;
export const STREAK_LIFE = 16;
const MOTE_SPEED = 3;
const CELL = 48;

/** 0: a streak's head, 1: its tail, 2: a mote. 15-bit (each channel a multiple of 8). */
export const WIND_COLORS: readonly number[] = [0xf8f8f8, 0xd0e0f0, 0xb8c8d0];

/** A streak: its row across the wind, its start along it, its longest length and its life's phase (frames). */
export type Streak = readonly [number, number, number, number];
/** A mote: its row across the wind, its start along it, its bob phase. */
export type Mote = readonly [number, number, number];

/** The streaks of each of the three cross-wind variants (a cell's index across the wind, mod 3). */
export const STREAKS: readonly (readonly Streak[])[] = [
  [[6, 4, 30, 0], [17, 38, 22, 10], [26, 30, 34, 6], [38, 14, 28, 11]],
  [[2, 30, 24, 5], [11, 22, 32, 3], [27, 2, 28, 9], [42, 36, 30, 14]],
  [[3, 40, 28, 8], [17, 10, 34, 13], [33, 26, 30, 2], [44, 6, 22, 12]],
];
export const MOTES: readonly (readonly Mote[])[] = [
  [[14, 8, 0], [40, 33, 9]],
  [[5, 27, 5], [33, 12, 12]],
  [[24, 44, 3], [45, 18, 11]],
];

export function windFrame(ms: number): number {
  return Math.floor(ms / WIND_FRAME_MS) % WIND_FRAMES;
}

/** A streak's length at `age` frames into its life: out of nothing, its longest at mid-life, gone at the end. */
export function streakLength(max: number, age: number): number {
  return Math.round(max * Math.sin((Math.PI * (age % STREAK_LIFE)) / STREAK_LIFE));
}

/** Art px (along, across) of an east wind turned to `dir` (x, y in the cell). */
function turn(dir: GustDir, along: number, across: number): [number, number] {
  switch (dir) {
    case 'right': return [along, across];
    case 'left': return [CELL - 1 - along, across];
    case 'down': return [across, along];
    case 'up': return [across, CELL - 1 - along];
  }
}

/** The px (x, y, colour index) of a cell of cross-wind variant `v` at frame `f`, for a gust blowing `dir`. */
export function windPixels(dir: GustDir, v: number, f: number): [number, number, number][] {
  const out: [number, number, number][] = [];
  const put = (along: number, across: number, c: number): void => {
    const [x, y] = turn(dir, ((along % CELL) + CELL) % CELL, across);
    out.push([x, y, c]);
  };
  for (const [across, start, max, phase] of STREAKS[((v % 3) + 3) % 3]) {
    const age = (f + phase) % STREAK_LIFE;
    const head = start + STREAK_SPEED * f;
    const len = streakLength(max, age);
    for (let k = 0; k < len; k++) {
      if (k < 5) {                                         // the bright head, 5 px long and 2 thick
        put(head - k, across, 0);
        put(head - k, across + 1, 0);
      } else if (k < 12) {                                 // the tail: solid, then every other px, 1 thick
        put(head - k, across, 1);
        if (k < 8) put(head - k, across + 1, 1);
      } else if ((k & 1) === 0) put(head - k, across, 1);
    }
  }
  for (const [across, start, phase] of MOTES[((v % 3) + 3) % 3]) {
    const t = (f + phase) % 16;
    const bob = t < 8 ? Math.floor(t / 4) : Math.floor((16 - t) / 4);   // 0, 1, 2 and back across the wind
    const along = start + MOTE_SPEED * f;
    const y = Math.min(CELL - 2, across + bob);
    put(along, y, 2);
    put(along + 1, y, 2);
    put(along, y + 1, 2);
    put(along + 1, y + 1, 2);
  }
  return out;
}

/** Every cell of the map's gusts (the first gust listed wins a cell), with its cross-wind variant. */
export function windCells(gusts: readonly MapGust[]): { x: number; y: number; gust: number; v: number }[] {
  const seen = new Set<string>();
  const out: { x: number; y: number; gust: number; v: number }[] = [];
  gusts.forEach((g, i) => {
    for (const [x0, y0, x1, y1] of g.rects) {
      for (let y = y0; y <= y1; y++) {
        for (let x = x0; x <= x1; x++) {
          if (seen.has(`${x},${y}`)) continue;
          seen.add(`${x},${y}`);
          out.push({ x, y, gust: i, v: g.dir === 'left' || g.dir === 'right' ? y % 3 : x % 3 });
        }
      }
    }
  });
  return out;
}
