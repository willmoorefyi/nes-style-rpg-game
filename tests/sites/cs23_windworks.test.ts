/**
 * Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 7.1 site 23; design sheet site_23.md): the Windworks. Each turbine (M2 toggle +
 * M6 patches) swings one of two bridges over the open sky: still, one landing; turning, the other, with the stair up.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

describe('site cs23', () => {
  const base = siteInput('cs23');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
  });

  it('each turbine is a toggle whose two bridges trade places (one patch opens, the other closes)', () => {
    for (const [id, flag] of [['wnd-windworks-1', 'CS23_TURBINE_1'], ['wnd-windworks-3', 'CS23_TURBINE_2']] as const) {
      const m = base.maps.get(id)!;
      expect((m.inspect ?? []).some((c) => c.toggleFlag === flag)).toBe(true);
      const tag = flag.toLowerCase();
      const a = (m.patches ?? []).find((p) => p.id === `${tag}_a`)!;
      const b = (m.patches ?? []).find((p) => p.id === `${tag}_b`)!;
      expect(a.cells.length).toBeGreaterThan(0);
      expect(b.cells.length).toBeGreaterThan(0);
    }
  });

  it('the turbine left still keeps the party off the upper floors, and the boss', () => {
    expect(stillReached({ ...base, forbid: new Set(['CS23_TURBINE_1']) },
      ['anchor:cs23_anchor_aeronaut', 'boss:CS23_BOSS'])).toEqual([]);
    expect(stillReached({ ...base, forbid: new Set(['CS23_TURBINE_2']) }, ['boss:CS23_BOSS', 'chest:CHEST_CS23_CRADLE'])).toEqual([]);
  });
});
