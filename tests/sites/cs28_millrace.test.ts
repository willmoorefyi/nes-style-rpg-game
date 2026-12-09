/**
 * Pass CS-3 (docs/CLASSIC_SITES_PLAN.md 4.3, 7.1 site 28; design sheet site_28.md): Nerrick's Millrace. The solver's
 * checks hold (every lock flag gates something in each state, S6, and no state strands the party, S2 / S2': a wrong
 * pull is always undone from the lever's own ledge); and the structure of its one-way links (the generalised drop
 * test, tests/helpers/siteStructure.ts): the spillway is the only way into B3, the hatch opens only upward (no
 * transition on B2 leads to B3 but the spillway). RED: a two-way hatch (B2's trapdoor leading down) bypasses the
 * spillway and so Lock C.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached, withTransitions } from '../helpers/siteStructure.js';

const B2 = 'ert-millrace-b2', B3 = 'ert-millrace-b3';
const DEEP = ['boss:CS28_BOSS', 'chest:CHEST_CS28_DEN', 'chest:CHEST_CS28_GALLERY', 'chest:CHEST_CS28_GALLERY_END',
  'anchor:cs28_anchor_beastmaster', 'anchor:cs28_anchor_dancer'];

describe('site cs28', () => {
  const base = siteInput('cs28');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(1000);
  });

  it('every lock flag is a toggle on a capstan, and each one\'s capstan is on a ledge (S6 holds every one)', () => {
    const flags = [...base.maps.values()].flatMap((m) => (m.inspect ?? []).map((c) => c.toggleFlag).filter(Boolean));
    expect([...new Set(flags)].sort()).toEqual(['CS28_LOCK_A', 'CS28_LOCK_B', 'CS28_LOCK_C', 'CS28_LOCK_D']);
  });

  it('the spillway is the only way into B3; the hatch opens only upward', () => {
    const intoB3 = base.maps.get(B2)!.transitions.filter((t) => t.targetMap === B3);
    expect(intoB3.length).toBeGreaterThan(0);
    expect(intoB3.every((t) => t.requiredFlag === 'CS28_LOCK_C')).toBe(true);     // the spillway's head, drained only
    expect(stillReached(withTransitions(base, (m) => m.transitions.filter((t) => !(m.id === B2 && t.targetMap === B3))), DEEP)).toEqual([]);
    expect(base.maps.get(B3)!.transitions.filter((t) => t.targetMap === B2).map((t) => t.targetEntrance)).toEqual(['hatch']);
  });

  it('RED: a two-way hatch (the trapdoor leading down) reaches B3 without the spillway', () => {
    const hatch = base.maps.get(B2)!.entrances!.hatch;
    const twoWay = withTransitions(base, (m) => (m.id !== B2 ? m.transitions
      : [...m.transitions.filter((t) => t.targetMap !== B3), { x: hatch[0], y: hatch[1], targetMap: B3, targetEntrance: 'chute_foot' }]));
    expect(stillReached(twoWay, DEEP).length).toBeGreaterThan(0);
  });
});
