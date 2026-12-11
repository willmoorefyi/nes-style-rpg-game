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
    expect([...new Set(flags)].sort()).toEqual(['CS20_MIRAGE', 'CS20_SHUTTER', 'CS20_SHUTTER_B2', 'CS20_SHUTTER_VAULT']);   // CS-L183
    expect(stillReached({ ...base, forbid: new Set(['CS20_SHUTTER_B2', 'CS20_SHUTTER_VAULT']) }, [...RUIN, ...BELOW]).length).toBe(RUIN.length + BELOW.length);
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
  it('CS-L183: every floor under the sand is dark; B2 and the vault have an optional shutter that widens the light', () => {
    const b1 = base.maps.get('wat-lost-oasis-ruin-b1')!.dark!;
    expect(b1).toMatchObject({ all: true, lightFlag: 'CS20_SHUTTER' });
    for (const [id, flag] of [['wat-lost-oasis-ruin-b2', 'CS20_SHUTTER_B2'], ['wat-lost-oasis-vault', 'CS20_SHUTTER_VAULT']] as const) {
      const m = base.maps.get(id)!;
      expect(m.dark).toMatchObject({ all: true, lightFlag: flag });
      expect(m.dark!.radius).toBeGreaterThan(m.dark!.radiusUnlit);
      const lever = (m.inspect ?? []).find((c) => c.setFlag === flag);
      expect(lever?.once).toBe(true);
      expect((m.patches ?? []).some((p) => p.flag === flag)).toBe(true);           // the shutter is drawn open (L4)
    }
    expect(base.site.shortcuts).toEqual(expect.arrayContaining(['CS20_SHUTTER_B2', 'CS20_SHUTTER_VAULT']));
    expect(base.maps.get('wat-lost-oasis')!.dark).toBeUndefined();                  // the court is open to the sun
  });
});
