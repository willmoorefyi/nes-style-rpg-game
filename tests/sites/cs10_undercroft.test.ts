/**
 * Pass CS-3 (docs/CLASSIC_SITES_PLAN.md 4.3, 7.1 site 10, D-CS19; design sheet site_10.md): the Melmond Undercroft.
 * The solver's checks hold from both hatches (S1 per door): each font's flag gates its mist banks (S6), and the four
 * fonts are a chain (font 1 the crypt stair, font 2 both aisles and font 3, font 3 the rot hall, font 4 the sanctum).
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

describe('site cs10', () => {
  const base = siteInput('cs10');

  it('the solver finds every chest, the boss and the anchor from each hatch, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(base.site.doors).toHaveLength(2);
  });

  it('the fonts are a chain: holding one dry loses everything past it', () => {
    const past: Record<string, string[]> = {
      CS10_FONT_1: ['chest:CHEST_CS10_WEST_AISLE', 'boss:CS10_BOSS'],
      CS10_FONT_2: ['chest:CHEST_CS10_EAST_AISLE', 'chest:CHEST_CS10_ROT_HALL_WEST', 'boss:CS10_BOSS'],
      CS10_FONT_3: ['chest:CHEST_CS10_ROT_HALL_EAST', 'boss:CS10_BOSS'],
      CS10_FONT_4: ['boss:CS10_BOSS', 'anchor:cs10_anchor_warlock'],
    };
    for (const [f, lost] of Object.entries(past)) {
      expect(stillReached({ ...base, forbid: new Set([f]) }, lost), f).toEqual([]);
    }
  });

  it('the mist drifts over every bank while its font is dry', () => {
    for (const m of base.maps.values()) {
      for (const p of (m.patches ?? []).filter((q) => q.id.startsWith('cs10_bank_'))) {
        const cells = new Set(p.cells.map(([x, y]) => `${x},${y}`));
        const drift = (m.mist ?? []).filter((d) => d.flag === p.flag).flatMap((d) => d.rows.flatMap(([y, x0, x1]) =>
          Array.from({ length: x1 - x0 + 1 }, (_, i) => `${x0 + i},${y}`)));
        for (const c of cells) expect(drift, `${m.id} ${p.id}`).toContain(c);
      }
    }
  });
});
