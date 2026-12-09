/**
 * Pass CS-3 (docs/CLASSIC_SITES_PLAN.md 4.3, 7.1 site 9; design sheet site_09.md): the Duergar Deepmine. The solver's
 * checks hold: the charges gate the three falls, the falls gate the yard, the stope and B4, the points' LEFT line gates
 * the west platform (S6, CS-3-M: a flagged line is a gate), and no line is bypassed on foot (the Gap and the clay sink
 * are rail-only). The incline is the only way down to B2 and the ladderway the only way up (one way, no transition on
 * B1 leads down but the incline).
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached, withTransitions } from '../helpers/siteStructure.js';

const B1 = 'ert-deepmine-b1', B2 = 'ert-deepmine-b2';

describe('site cs09', () => {
  const base = siteInput('cs09');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(1000);
  });

  it('seven rail lines: the incline, the two trestles, the points\' two branches and two return carts', () => {
    const lines = [...base.maps.values()].flatMap((m) => (m.conveyors ?? []).map((c) => c.id)).sort();
    expect(lines).toEqual(['incline', 'points_left', 'points_right', 'return_east', 'return_west', 'trestle_east', 'trestle_west']);
    const left = base.maps.get('ert-deepmine-b3')!.conveyors!.find((c) => c.id === 'points_left')!;
    expect(left.requiredFlag).toBe('CS09_POINTS');
  });

  it('the incline is the only way down to B2; the ladderway only comes up', () => {
    const down = base.maps.get(B1)!.transitions.filter((t) => t.targetMap === B2);
    expect(down.map((t) => t.targetEntrance)).toEqual(['incline_foot']);
    const noIncline = { ...base, noLines: new Set(['incline']) };
    expect(stillReached(noIncline, ['boss:CS09_BOSS', 'chest:CHEST_CS09_FOREMAN'])).toEqual([]);
    expect(base.maps.get(B2)!.transitions.filter((t) => t.targetMap === B1).map((t) => t.targetEntrance)).toEqual(['ladderway']);
    const noLadder = withTransitions(base, (m) => m.transitions.filter((t) => !(m.id === B2 && t.targetMap === B1)));
    expect(solveSite(noLadder).checks.S2.length).toBeGreaterThan(0);      // B2 would be a trap without it
  });
});
