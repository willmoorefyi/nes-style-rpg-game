/**
 * Pass CS-4 (docs/CLASSIC_SITES_PLAN.md 7.1 site 14; design sheet site_14.md, CS-L66): the Ember Shrine. Three sluice
 * wheels (M2 toggles over M6 swaps): each sends the lava down one channel and cools the other to a crust that can be
 * walked, so S6 holds every sluice in both states. CS-L70: the canoe never launches on a site map; RED: with the canoe
 * allowed (as the field rules allowed it on any River or Lake cell) the party paddles the lava past sluice A.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

const DEEP = ['boss:CS14_BOSS', 'chest:CHEST_CS14_HEARTH', 'chest:CHEST_CS14_GALLERY', 'anchor:cs14_anchor_summoner'];

describe('site cs14', () => {
  const base = siteInput('cs14');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(1000);
  });

  it('the three sluices are toggles; the party holds the canoe here (band B5) and the site refuses it', () => {
    const flags = [...base.maps.values()].flatMap((m) => (m.inspect ?? []).map((c) => c.toggleFlag).filter(Boolean));
    expect([...new Set(flags)].sort()).toEqual(['CS14_SLUICE_A', 'CS14_SLUICE_B', 'CS14_SLUICE_C']);
    expect(base.items).toContain('canoe');
    expect(stillReached({ ...base, forbid: new Set(['CS14_SLUICE_A']) }, DEEP)).toEqual([]);
  });

  it('RED: with the canoe allowed the lava is paddled and sluice A gates nothing', () => {
    // CS-L330: off the world map only a `canoe: true` stand-in floats the canoe, so the RED case opts the maps in
    const canoe = { ...base, forbid: new Set(['CS14_SLUICE_A']),
      maps: new Map([...base.maps].map(([id, m]) => [id, { ...m, noCanoe: undefined, canoe: true as const }])) };
    expect(stillReached(canoe, DEEP).length).toBeGreaterThan(0);
  });

  it('CS-L330: without noCanoe the site still refuses the canoe (only the world map floats it): sluice A gates', () => {
    const plain = { ...base, forbid: new Set(['CS14_SLUICE_A']),
      maps: new Map([...base.maps].map(([id, m]) => [id, { ...m, noCanoe: undefined }])) };
    expect(stillReached(plain, DEEP)).toEqual([]);
  });
});
