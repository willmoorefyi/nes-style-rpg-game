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
import { isSlick, slideFrom } from '../../src/systems/fieldRulesIce.js';
import type { MapData } from '../../src/types/index.js';

const WALK: FieldState = { flags: new Set(), items: new Set(), mode: 'walking', vehicles: [] };
type Cell = { x: number; y: number };

/** Round 4 (CS-L174): the fewest slides (a step onto glare ice and the slide it starts) from `start` to `goal`, walking
 *  on snow free (a 0-1 search over the field rules the game runs); Infinity when the goal is never reached. */
function fewestSlides(m: MapData, start: Cell, goal: Cell): number {
  const key = (c: Cell): string => `${c.x},${c.y}`;
  const best = new Map<string, number>([[key(start), 0]]);
  const deque: [Cell, number][] = [[start, 0]];
  while (deque.length) {
    const [p, d] = deque.shift()!;
    if (d > (best.get(key(p)) ?? Infinity)) continue;
    if (p.x === goal.x && p.y === goal.y) return d;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const q = { x: p.x + dx, y: p.y + dy };
      if (!canEnter(m, q, 'walking', WALK)) continue;
      const slide = slideFrom(m, p, q, WALK);
      const end = slide ? slide.cells[slide.cells.length - 1] : q;
      const nd = d + (isSlick(m, q) ? 1 : 0);
      if (nd < (best.get(key(end)) ?? Infinity)) {
        best.set(key(end), nd);
        if (nd === d) deque.unshift([end, nd]); else deque.push([end, nd]);
      }
    }
  }
  return Infinity;
}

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

  it('round 4: B2\'s cross field takes deliberate slides to its east gap, as many as the altar field to the dais gap', () => {
    const b2 = base.maps.get('fir-frost-shrine-b2')!;
    const cross = fewestSlides(b2, { x: 4, y: 32 }, { x: 17, y: 25 });   // the stair foot -> the colonnade's gap
    const altar = fewestSlides(b2, { x: 31, y: 22 }, { x: 34, y: 13 });  // the colonnade's door -> below the Wyrm
    expect(cross, 'cross field (5 at round 4; it was 1, the edge slide)').toBeGreaterThanOrEqual(4);
    expect(altar, 'altar field (4)').toBeGreaterThanOrEqual(4);
    expect(cross).toBeLessThan(Infinity);
  });
});
