/**
 * Pass CS-6 (docs/CLASSIC_SITES_PLAN.md 7.1 site 20; design sheet site_20.md): the Lost Oasis. The court's doorways are
 * mirages (M8: each one walks the party back to the south gate) until the windlass at the well (`CS20_MIRAGE`, once)
 * walls them and opens the true door; below, the sun shutter (`CS20_SHUTTER`, once) opens the sun door in the dark hall.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

const RUIN = ['chest:CHEST_CS20_NICHE', 'boss:CS20_BOSS', 'chest:CHEST_CS20_VAULT_KING', 'anchor:cs20_anchor_ninja'];
const BELOW = ['chest:CHEST_CS20_LOWER_WEST', 'boss:CS20_BOSS', 'anchor:cs20_anchor_beastmaster'];

describe('site cs20', () => {
  const base = siteInput('cs20');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(1000);
  });

  it('the windlass and the shutter are set once, and each one keeps the party out of what lies past it', () => {
    const flags = [...base.maps.values()].flatMap((m) => (m.inspect ?? []).map((c) => c.setFlag).filter(Boolean));
    expect([...new Set(flags)].sort()).toEqual(['CS20_MIRAGE', 'CS20_SHUTTER']);
    expect(stillReached({ ...base, forbid: new Set(['CS20_MIRAGE']) }, RUIN)).toEqual([]);
    expect(stillReached({ ...base, forbid: new Set(['CS20_SHUTTER']) }, BELOW)).toEqual([]);
  });

  it('every mirage doorway turns the party back to the south gate', () => {
    const court = base.maps.get('wat-lost-oasis')!;
    const lost = court.transitions.filter((t) => t.targetMap === 'wat-lost-oasis');
    expect(lost.length).toBe(2);
    for (const t of lost) expect(t.targetEntrance).toBe('lost');
    expect(court.transitions.find((t) => t.targetMap === 'wat-lost-oasis-ruin-b1')?.requiredFlag).toBe('CS20_MIRAGE');
  });
});
