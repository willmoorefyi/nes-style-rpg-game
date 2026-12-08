/** Pass CS (docs/CLASSIC_SITES_PLAN.md 4.3): site cs05's solver checks S1-S5 and S2' hold. */
import { describe, expect, it } from 'vitest';
import { loadSiteRepo, solverInput } from '../../src/sites/siteLoad.js';
import { solveSite } from '../../src/sites/siteSolver.js';

describe('site cs05', () => {
  it('the solver finds every chest, the boss and the anchors from each door, and a way out from every state', () => {
    const repo = loadSiteRepo();
    const input = solverInput(repo, repo.sites.sites.find((s) => s.id === 'cs05')!);
    if (typeof input === 'string') throw new Error(input);
    const r = solveSite(input);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(100);
  });
});
