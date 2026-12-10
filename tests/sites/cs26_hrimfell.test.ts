/**
 * Pass CS-6 (docs/CLASSIC_SITES_PLAN.md 7.1 site 26; design sheet site_26.md): Hrimfell. The whiteout (M8: every way
 * out of a field but the cairn's leads back to F0) and the flame timer (M11: a brazier's `CS26_KINDLE` lights the
 * flame for 30 steps; while `CS26_FLAME` holds the ice seals stand melted). Every hall past a seal has its brazier, so
 * a party whose flame went out relights it where it stands (S2, S2').
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

const DEEP = ['boss:CS26_BOSS', 'chest:CHEST_CS26_BIER', 'chest:CHEST_CS26_HALL', 'anchor:cs26_anchor_apothecary'];

describe('site cs26', () => {
  const base = siteInput('cs26');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(1000);
  });

  it('the braziers start a 30-step flame; without it the seals keep the party out of the jarl\'s hall', () => {
    expect(base.maps.get('wat-hrimfell-2')!.timers).toEqual([{ id: 'flame', startFlag: 'CS26_KINDLE', litFlag: 'CS26_FLAME', steps: 30 }]);
    expect(stillReached({ ...base, forbid: new Set(['CS26_FLAME']) }, DEEP)).toEqual([]);
  });

  it('RED: a flame of 1 step goes out before any seal is reached', () => {
    const short = { ...base, maps: new Map([...base.maps].map(([id, m]) => [id, m.timers
      ? { ...m, timers: m.timers.map((t) => ({ ...t, steps: 1 })) } : m])) };
    expect(stillReached(short, DEEP)).toEqual([]);
  });
});
