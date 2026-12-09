/**
 * Pass CS-4 (docs/CLASSIC_SITES_PLAN.md 7.1 site 12; design sheet site_12.md): the Sand-Keel. The four sand-valves
 * are M2 toggles over M6 swaps (`cs_fir_common.swap`): each sends the sand down one hold's chutes and empties the
 * other, so S6 holds every valve in both states. The keel hold (the boss) is open only with valve D turned; the site
 * refuses the canoe (CS-L70), so the sand is never crossed by boat. RED: the keel's sand left open in the base state
 * bypasses valve D.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached, withCells } from '../helpers/siteStructure.js';

const KEEL3 = 'fir-sand-keel-3';
const DEEP = ['boss:CS12_BOSS', 'chest:CHEST_CS12_KEEL', 'chest:CHEST_CS12_KEEL_ALCOVE'];

describe('site cs12', () => {
  const base = siteInput('cs12');

  it('the solver finds every chest, the boss and the anchor, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(1000);
  });

  it('the four valves are toggles, and every site map refuses the canoe', () => {
    const flags = [...base.maps.values()].flatMap((m) => (m.inspect ?? []).map((c) => c.toggleFlag).filter(Boolean));
    expect([...new Set(flags)].sort()).toEqual(['CS12_VALVE_A', 'CS12_VALVE_B', 'CS12_VALVE_C', 'CS12_VALVE_D']);
    for (const m of base.maps.values()) expect(m.noCanoe, m.id).toBe(true);
  });

  it('RED: the keel\'s sand opened in the base state reaches the boss without valve D', () => {
    const m = base.maps.get(KEEL3)!;
    const keel = m.patches!.find((p) => p.id === 'cs12_valve_d_b')!.cells;
    const forbidD = { ...withCells(base, KEEL3, keel, true), forbid: new Set(['CS12_VALVE_D']) };
    expect(stillReached({ ...base, forbid: new Set(['CS12_VALVE_D']) }, DEEP)).toEqual([]);
    expect(stillReached(forbidD, DEEP).length).toBeGreaterThan(0);
  });
});
