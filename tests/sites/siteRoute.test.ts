/**
 * CS-1L, lesson L8 (docs/CLASSIC_SITES_PLAN.md 18): the solver's witness route for the browser walkthrough
 * (`npm run sites:walk`). For every site it starts at a door that needs no site flag, holds no site flag there, ends
 * its first leg on the boss (the boss flag set by the last step only, the site's shortcuts set on the way) and its
 * second on a way out of the site.
 */
import { describe, expect, it } from 'vitest';
import { loadSiteRepo, solverInput } from '../../src/sites/siteLoad.js';
import { siteRoute } from '../../src/sites/siteRoute.js';

const repo = loadSiteRepo();

describe('the site walkthrough routes', () => {
  for (const site of repo.sites.sites) {
    it(`${site.id}: door -> boss -> out`, () => {
      const input = solverInput(repo, site);
      if (typeof input === 'string') throw new Error(input);
      const r = siteRoute(input);
      if (typeof r === 'string') throw new Error(r);
      expect(r.start.flags).toEqual([]);
      const last = r.toBoss[r.toBoss.length - 1];
      const boss = site.boss;
      if (boss) {                                                  // CS-5: a quiet site (the hut) walks to its chest
        expect(last.to.flags).toContain(boss);
        expect(r.toBoss.slice(0, -1).every((s) => !s.to.flags.includes(boss))).toBe(true);
      }
      for (const f of site.shortcuts ?? []) expect(last.to.flags).toContain(f);   // beacon-2x3: the walk sets them
      const out = r.toExit[r.toExit.length - 1];
      const t = input.maps.get(out.to.map)!.transitions.find((x) => x.x === out.to.x && x.y === out.to.y);
      expect(t && !input.maps.has(t.targetMap)).toBe(true);
    });
  }
});
