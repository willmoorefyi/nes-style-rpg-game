/**
 * Pass CS-6 (docs/CLASSIC_SITES_PLAN.md 7.1 site 19; design sheet site_19.md): the Drowned Galleon. Two pump wheels
 * (M2 toggles over M6 swaps): each drains one compartment and floods its pair, so S6 holds both pumps in both states.
 * The door is Onrac's diving-bell plank, a town door that needs the oxyale (CS-L102).
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { SITES } from '../helpers/sitesRepo.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

const HOLD = ['boss:CS19_BOSS', 'chest:CHEST_CS19_TREASURE', 'chest:CHEST_CS19_CARGO', 'anchor:cs19_anchor_apothecary'];

describe('site cs19', () => {
  const base = siteInput('cs19');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(1000);
  });

  it('the two pumps are toggles, and each one alone keeps the party out of the hold', () => {
    const flags = [...base.maps.values()].flatMap((m) => (m.inspect ?? []).map((c) => c.toggleFlag).filter(Boolean));
    expect([...new Set(flags)].sort()).toEqual(['CS19_PUMP_A', 'CS19_PUMP_B']);
    for (const f of ['CS19_PUMP_A', 'CS19_PUMP_B']) expect(stillReached({ ...base, forbid: new Set([f]) }, HOLD), f).toEqual([]);
  });

  it('the door is the town plank, behind the oxyale', () => {
    const s = SITES.sites.find((x) => x.id === 'cs19')!;
    expect(s.doors).toMatchObject([{ kind: 'town', map: 'onrac', entrance: 'galleon', target: 'wat-galleon-1' }]);
    expect(s.needs).toEqual(['oxyale']);
  });

  it('pump A unturned leaves the starboard cabin drained (its chests in reach) and the fore ladder under water', () => {
    expect(stillReached({ ...base, forbid: new Set(['CS19_PUMP_A']) }, ['chest:CHEST_CS19_STAR_A', 'chest:CHEST_CS19_TIER']))
      .toEqual(['chest:CHEST_CS19_STAR_A']);
  });
});
