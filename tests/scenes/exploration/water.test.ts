/**
 * CS-2 fix2 (the user's playtest round 3, item 9; lesson L28 of docs/CLASSIC_SITES_PLAN.md 18): the site maps' water
 * effect. The motion is pure (waterMotion.ts): ripple dashes drift a px a frame and wrap inside their cell, so
 * neighbouring cells join; glints show three frames each on a schedule offset per cell. Every site map with water
 * carries the compiler's `water` (its cells, two 15-bit colours), and the field draws it allocation-free (one shared
 * context per frame).
 */
import { describe, expect, it } from 'vitest';
import { glintOffset, glintRuns, rippleRuns, waterCells, waterFrame, WATER_FRAMES, WATER_FRAME_MS } from '../../../src/scenes/exploration/water/waterMotion.js';
import { WaterShimmer } from '../../../src/scenes/exploration/water/WaterShimmer.js';
import { compiled, SITE_MAP_IDS } from '../../helpers/sitesRepo.js';

const is15 = (v: number): boolean => [16, 8, 0].every((s) => ((v >> s) & 7) === ((v >> (s + 5)) & 7));

describe('L28: water on the site maps', () => {
  it('the ripples drift east a px a frame and wrap in the cell; the loop closes', () => {
    const a = rippleRuns(0, 0), b = rippleRuns(0, 1);
    expect(b[0][0]).toBe((a[0][0] + 1) % 48);
    for (let f = 0; f < WATER_FRAMES; f++) for (const [x, , len] of rippleRuns(1, f)) expect(x + len).toBeLessThanOrEqual(48);
    expect(rippleRuns(0, WATER_FRAMES)).toEqual(rippleRuns(0, 0));
    expect(waterFrame(WATER_FRAMES * WATER_FRAME_MS)).toBe(0);
  });

  it('each glint shows three frames; cells twinkle out of step', () => {
    const shown = Array.from({ length: WATER_FRAMES }, (_, f) => glintRuns(f).length).reduce((a, b) => a + b, 0);
    expect(shown).toBe(6 * 3);
    expect(glintOffset(3, 4)).not.toBe(glintOffset(4, 4));
    expect(waterCells([[2, 5, 7]])).toEqual([[5, 2], [6, 2], [7, 2]]);
  });

  for (const id of [...SITE_MAP_IDS].sort()) {
    const m = compiled(id);
    const wet = (m.collision as number[]).some((t) => t === 2 || t === 11);
    if (!wet) continue;
    it(`${id}: its water carries the effect, in 15-bit colours`, () => {
      expect(m.water, 'MapData.water').toBeDefined();
      expect(is15(m.water!.ripple) && is15(m.water!.glint)).toBe(true);
      const cells = waterCells(m.water!.rows);
      for (const [x, y] of cells) expect([2, 11]).toContain((m.collision as number[])[y * m.width + x]);
    });
  }

  it('the shimmer shares its frames: a frame swaps contexts and builds none', () => {
    const w = { rows: [[0, 0, 3], [1, 0, 3]] as [number, number, number][], ripple: 0x6ba5d6, glint: 0xcee7f7 };
    const a = new WaterShimmer(w, 96), b = new WaterShimmer(w, 96);
    expect(a.cells).toBe(8);
    a.draw(0);
    b.draw(0);
    const ctx = (s: WaterShimmer): unknown[] => s.nodes.map((n) => (n as unknown as { context: unknown }).context);
    expect(ctx(a)).toEqual(ctx(b));                     // the same shared contexts
    a.draw(WATER_FRAME_MS * 5);
    expect(ctx(a)[0]).not.toBe(ctx(b)[0]);
    a.destroy();
    b.destroy();
  });
});
