/**
 * Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 7.1 site 22; design sheet site_22.md): Cairnmoor. Four barrow mouths come down
 * into one moot hall; the east and west wards (`CS22_WARD_E`, `CS22_WARD_W`, once) must both be awake, in either
 * order, before the capstone (`CS22_CAPSTONE`, its look's `requiredFlags`) lifts over the stair to the deep barrows.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

const DEEP = ['chest:CHEST_CS22_GALLERY_WEST', 'chest:CHEST_CS22_THRONE', 'boss:CS22_BOSS', 'anchor:cs22_anchor_warlock'];

describe('site cs22', () => {
  const base = siteInput('cs22');
  const hub = base.maps.get('wnd-cairnmoor-b1')!;

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
  });

  it('four mouths lead into the one hall, each back out to its own barrow on the moor', () => {
    const outs = hub.transitions.filter((t) => t.targetMap === 'overworld').map((t) => t.targetEntrance);
    expect([...new Set(outs)].sort()).toEqual(['wnd_cairn_1', 'wnd_cairn_2', 'wnd_cairn_3', 'wnd_cairn_4']);
    for (const e of ['from_n', 'from_e', 'from_s', 'from_w']) expect(hub.entrances?.[e]).toBeDefined();
  });

  it('the capstone needs both wards (either order), and each ward alone keeps the deep barrows shut', () => {
    const cap = (hub.inspect ?? []).find((c) => c.setFlag === 'CS22_CAPSTONE')!;
    expect([...(cap.requiredFlags ?? [])].sort()).toEqual(['CS22_WARD_E', 'CS22_WARD_W']);
    expect(hub.transitions.filter((t) => t.targetMap === 'wnd-cairnmoor-b2').every((t) => t.requiredFlag === 'CS22_CAPSTONE')).toBe(true);
    for (const f of ['CS22_WARD_E', 'CS22_WARD_W', 'CS22_CAPSTONE'])
      expect(stillReached({ ...base, forbid: new Set([f]) }, DEEP)).toEqual([]);
  });
});
