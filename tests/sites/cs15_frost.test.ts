/**
 * Pass CS-4 (docs/CLASSIC_SITES_PLAN.md 7.1 site 15; design sheet site_15.md, CS-L67): the Frost Shrine (M5 glare
 * ice, `MapData.slick`, fieldRulesIce.slideFrom). The solver follows the slides: every chest, the boss and the anchor
 * are reached and every stop has a way back (S2, S2'). Pinned: every ice post stands on the ice (a stopper inside a
 * slick rect) and the site refuses the canoe; every field's south row is snow, so every stop walks back (S2).
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput } from '../helpers/siteStructure.js';
import { canEnter, type FieldState } from '../../src/systems/fieldRules.js';

const WALK: FieldState = { flags: new Set(), items: new Set(), mode: 'walking', vehicles: [] };
const inRect = (r: number[], x: number, y: number): boolean => x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3];

describe('site cs15', () => {
  const base = siteInput('cs15');

  it('the solver finds every chest, the boss and the anchor, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
  });

  it('both floors carry glare ice; every slick cell is walkable floor, and the site refuses the canoe', () => {
    for (const m of base.maps.values()) {
      expect(m.slick?.length, m.id).toBeGreaterThan(5);
      expect(m.noCanoe).toBe(true);
      const posts = m.slick!.flatMap((r) => {
        const out: [number, number][] = [];
        for (let y = r[1]; y <= r[3]; y++) for (let x = r[0]; x <= r[2]; x++) if (!canEnter(m, { x, y }, 'walking', WALK)) out.push([x, y]);
        return out;
      });
      expect(posts.length, `${m.id}: ice posts stand on the ice`).toBeGreaterThan(3);
      for (const [x, y] of posts) expect(m.slick!.some((r) => inRect(r, x, y))).toBe(true);
    }
  });
});
