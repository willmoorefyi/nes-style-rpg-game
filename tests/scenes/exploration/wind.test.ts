/**
 * Playtest fix 4 (cs-r4-mech, CS-L180): the Stormspire's gusts drawn in motion (wind/windMotion.ts, pure;
 * wind/WindStreaks.ts, the nodes). The wind moves downwind frame by frame, loops, tiles along and across the wind,
 * keeps 15-bit colours, and shows only while its gust blows on the live flags.
 */
import { describe, expect, it } from 'vitest';
import { STREAK_SPEED, windCells, windFrame, windPixels, WIND_COLORS, WIND_FRAMES, WIND_FRAME_MS }
  from '../../../src/scenes/exploration/wind/windMotion.js';
import { WindStreaks } from '../../../src/scenes/exploration/wind/WindStreaks.js';
import type { MapGust } from '../../../src/types/sites.js';

const heads = (dir: MapGust['dir'], v: number, f: number): string[] =>
  windPixels(dir, v, f).filter(([, , c]) => c === 0).map(([x, y]) => `${x},${y}`).sort();

describe('CS-L180: the wind in motion', () => {
  it('every px is inside its cell and every colour is 15-bit', () => {
    for (const dir of ['up', 'down', 'left', 'right'] as const) {
      for (let v = 0; v < 3; v++) {
        for (let f = 0; f < WIND_FRAMES; f++) {
          for (const [x, y, c] of windPixels(dir, v, f)) {
            expect(x >= 0 && x < 48 && y >= 0 && y < 48).toBe(true);
            expect(c).toBeLessThan(WIND_COLORS.length);
          }
        }
      }
    }
    for (const c of WIND_COLORS) for (const sh of [0, 8, 16]) expect(((c >> sh) & 0xff) % 8).toBe(0);
  });

  it('the streaks race downwind and the motion never stands still', () => {
    for (let f = 0; f < WIND_FRAMES; f++) expect(heads('right', 0, f)).not.toEqual(heads('right', 0, (f + 1) % WIND_FRAMES));
    // a head px at (x, y) on frame f is at (x + STREAK_SPEED, y) on frame f + 1, wrapped in the cell (an east wind)
    const a = new Set(heads('right', 1, 5));
    const b = heads('right', 1, 6).map((k) => k.split(',').map(Number));
    expect(b.some(([x, y]) => a.has(`${(x - STREAK_SPEED + 48) % 48},${y}`))).toBe(true);
    // a north wind is the east wind turned: its heads move up
    const n5 = windPixels('up', 1, 5).filter(([, , c]) => c === 0).map(([x, y]) => `${x},${y}`);
    const n6 = windPixels('up', 1, 6).filter(([, , c]) => c === 0);
    expect(n6.some(([x, y]) => n5.includes(`${x},${(y + STREAK_SPEED) % 48}`))).toBe(true);
  });

  it('loops in WIND_FRAMES frames, and the frame follows the clock', () => {
    expect(windPixels('left', 2, 0)).toEqual(windPixels('left', 2, WIND_FRAMES));
    expect(windFrame(0)).toBe(0);
    expect(windFrame(WIND_FRAME_MS * 3 + 1)).toBe(3);
    expect(windFrame(WIND_FRAME_MS * WIND_FRAMES)).toBe(0);
  });

  it('one cell per gust cell (the first gust wins), its variant across the wind', () => {
    const gusts: MapGust[] = [{ id: 'a', rects: [[2, 3, 4, 4]], dir: 'right', cells: 1 },
      { id: 'b', rects: [[4, 4, 4, 6]], dir: 'down', cells: 1 }];
    const cells = windCells(gusts);
    expect(cells.length).toBe(6 + 2);
    expect(cells.find((c) => c.x === 4 && c.y === 4)?.gust).toBe(0);
    expect(cells.find((c) => c.x === 2 && c.y === 4)?.v).toBe(1);   // an east wind varies by row
    expect(cells.find((c) => c.x === 4 && c.y === 6)?.v).toBe(1);   // a south wind by column
  });

  it('shows only while its gust blows', () => {
    const w = new WindStreaks([{ id: 'a', rects: [[0, 0, 1, 1]], dir: 'up', cells: 1, calmFlag: 'CS16_LOUVRE_A' },
      { id: 'b', rects: [[3, 0, 3, 0]], dir: 'left', cells: 1, requiredFlag: 'CS16_LOUVRE_A' }], 96, 999);
    w.follow(() => false);
    expect(w.visibleCount).toBe(4);
    w.follow((f) => f === 'CS16_LOUVRE_A');
    expect(w.visibleCount).toBe(1);
    expect(w.nodes.every((n) => n.zIndex === 999)).toBe(true);
    w.draw(WIND_FRAME_MS * 2);
    w.destroy();
  });
});
