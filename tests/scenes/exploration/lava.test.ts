/**
 * Classic pass T0 (CS-L207): lava in motion. A source opts in with `lava: {ground: <legend name>}`; the compiler
 * writes `MapData.lava` (the water's shape: the lava cells as runs, patches, two 15-bit colours from the loaded lava
 * texture) and the field draws it with the water's shimmer under the lava motion (lava/lavaMotion.ts: slow veins that
 * creep east a px a frame and wrap in their cell, bubbles that swell and burst on a per-cell schedule). Pure,
 * deterministic, whole px, patch-aware. Gurgu's five floors carry it over exactly their lava hazard cells.
 */
import { describe, expect, it } from 'vitest';
import { bubbleOffset, bubbleRuns, LAVA_FRAMES, LAVA_FRAME_MS, LAVA_MOTION, lavaFrame, veinRuns } from '../../../src/scenes/exploration/lava/lavaMotion.js';
import { waterCells, wetCells } from '../../../src/scenes/exploration/water/waterMotion.js';
import { WaterShimmer } from '../../../src/scenes/exploration/water/WaterShimmer.js';
import { validateMapSiteFields } from '../../../src/core/schemaValidationSites.js';
import { compiled } from '../../helpers/sitesRepo.js';

const is15 = (v: number): boolean => [16, 8, 0].every((s) => ((v >> s) & 7) === ((v >> (s + 5)) & 7));

describe('T0: lava motion', () => {
  it('the veins creep east a px a frame, wrap in the cell, and the loop closes', () => {
    expect(veinRuns(0, 1)[0][0]).toBe((veinRuns(0, 0)[0][0] + 1) % 48);
    for (let f = 0; f < LAVA_FRAMES; f++) {
      for (const v of [0, 1]) for (const [x, y, len] of veinRuns(v, f)) {
        expect(x).toBeGreaterThanOrEqual(0); expect(x + len).toBeLessThanOrEqual(48); expect(y).toBeLessThan(48);
      }
    }
    expect(veinRuns(1, LAVA_FRAMES)).toEqual(veinRuns(1, 0));
    expect(lavaFrame(LAVA_FRAMES * LAVA_FRAME_MS)).toBe(0);
    expect(LAVA_FRAME_MS).toBeGreaterThan(90);               // slower than the water
  });

  it('a bubble swells over three frames and bursts on the fourth; cells seethe out of step', () => {
    const widths = [0, 1, 2].map((f) => Math.max(...bubbleRuns(f).filter(([, y]) => Math.abs(y - 10) <= 2).map(([, , w]) => w)));
    expect(widths).toEqual([1, 3, 5]);
    expect(bubbleRuns(3).filter(([x]) => Math.abs(x - 12) <= 2).length).toBe(2);
    expect(bubbleRuns(6).length).toBe(0);
    for (let f = 0; f < LAVA_FRAMES; f++) for (const [x, y, w] of bubbleRuns(f)) {
      expect(x).toBeGreaterThanOrEqual(0); expect(x + w).toBeLessThanOrEqual(48); expect(y).toBeGreaterThanOrEqual(0); expect(y).toBeLessThan(48);
    }
    expect(bubbleOffset(3, 4)).not.toBe(bubbleOffset(4, 4));
  });

  it('patch-aware: a set patch crusts (or floods) its cells', () => {
    const lava = { rows: [[0, 0, 3]] as [number, number, number][], ripple: 0xef6b21, glint: 0xf7c673,
      patches: [{ flag: 'CRUST', rows: [[0, 2, 3]] as [number, number, number][], wet: false }] };
    expect(wetCells(lava, () => false).size).toBe(4);
    expect([...wetCells(lava, (f) => f === 'CRUST')].sort()).toEqual(['0,0', '1,0']);
    const s = new WaterShimmer(lava, 96, LAVA_MOTION);
    s.follow((f) => f === 'CRUST');
    expect(s.wetCount).toBe(2);
    s.draw(0);
    const ctx = (): unknown => (s.nodes[0] as unknown as { context: unknown }).context;
    const first = ctx();
    s.draw(LAVA_FRAME_MS * 3);
    expect(ctx()).not.toBe(first);
    s.destroy();
  });

  it('the schema takes a lava field and refuses a bad colour', () => {
    const map = { width: 4, height: 2, lava: { rows: [[0, 0, 3]], ripple: 0xef6b21, glint: 0xf7c673 } };
    expect(() => validateMapSiteFields(map as never, 4, 2)).not.toThrow();
    expect(() => validateMapSiteFields({ ...map, lava: { ...map.lava, glint: 0x123456 } } as never, 4, 2)).toThrow(/MapData\.lava\.glint/);
  });

  for (const id of ['gurgu-b1', 'gurgu-b2', 'gurgu-b3', 'gurgu-b4', 'gurgu-b5']) {
    it(`${id}: its lava moves over exactly its lava hazard cells, in 15-bit colours`, () => {
      const m = compiled(id);
      expect(m.lava, 'MapData.lava').toBeDefined();
      expect(is15(m.lava!.ripple) && is15(m.lava!.glint)).toBe(true);
      const haz = new Set<string>();
      for (const h of m.hazards ?? []) for (const [x0, y0, x1, y1] of h.rects) {
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) haz.add(`${x},${y}`);
      }
      expect(new Set(waterCells(m.lava!.rows).map(([x, y]) => `${x},${y}`))).toEqual(haz);
    });
  }
});
