/**
 * Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 7.1 site 25; design sheet site_25.md): Castle Nocturne. In each mirror hall
 * (2F, 4F) two mirrors (M2 toggles) throw moonlight on the moon door, which opens (once) only while both beams fall on
 * it (its look's `requiredFlags`, either order).
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

const HALLS = [['wnd-nocturne-2f', 'CS25_MOON_A', ['CS25_MIRROR_A1', 'CS25_MIRROR_A2']],
  ['wnd-nocturne-4f', 'CS25_MOON_B', ['CS25_MIRROR_B1', 'CS25_MIRROR_B2']]] as const;

describe('site cs25', () => {
  const base = siteInput('cs25');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
  });

  it('each moon door needs both of its hall\'s mirrors, and each mirror draws its beam (a patch on its flag)', () => {
    for (const [id, door, mirrors] of HALLS) {
      const m = base.maps.get(id)!;
      const look = (m.inspect ?? []).find((c) => c.setFlag === door)!;
      expect([...(look.requiredFlags ?? [])].sort()).toEqual([...mirrors].sort());
      for (const f of mirrors) {
        expect((m.inspect ?? []).some((c) => c.toggleFlag === f)).toBe(true);
        expect((m.patches ?? []).some((p) => p.flag === f && p.id.endsWith('_beam'))).toBe(true);
      }
      expect((m.keyItemGates ?? []).filter((g) => g.requiredFlag === door).length).toBe(2);
    }
  });

  it('one mirror left dark keeps the upper castle shut', () => {
    for (const f of ['CS25_MIRROR_A1', 'CS25_MIRROR_A2', 'CS25_MOON_A'])
      expect(stillReached({ ...base, forbid: new Set([f]) }, ['chest:CHEST_CS25_GALLERY_WEST', 'boss:CS25_BOSS'])).toEqual([]);
    for (const f of ['CS25_MIRROR_B1', 'CS25_MIRROR_B2', 'CS25_MOON_B'])
      expect(stillReached({ ...base, forbid: new Set([f]) }, ['anchor:cs25_anchor_necromancer', 'boss:CS25_BOSS'])).toEqual([]);
  });
});
