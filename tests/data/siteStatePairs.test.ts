/**
 * CS-1L, lesson L4 (docs/CLASSIC_SITES_PLAN.md 18; src/sites/statePairs.ts): every flag-driven prop of a site (a
 * lever, a plate, a patch prop, a lamp; on its maps and on its world elements' maps) has drawn off and on art. RED
 * fixtures: a lever whose art never changes, a plate that is a bare tile, a lamp whose flame burns over cold art.
 * `npm run sites:pairs` prints the same pairs for a wave's art pack brief.
 */
import { describe, expect, it } from 'vitest';
import { missing, pairs, type SourceMap } from '../../src/sites/statePairs.js';
import { SITES, sourceRaw } from '../helpers/sitesRepo.js';

const src = (id: string): SourceMap => sourceRaw(id) as unknown as SourceMap;

describe('L4: flag-driven props have on and off art', () => {
  for (const site of SITES.sites) {
    it(`${site.id}: every pair is drawn`, () => {
      const flags = new Set((site.worldElements ?? []).map((e) => e.flag));
      const all = [...site.maps.flatMap((m) => pairs(src(m.id))),
        ...[...new Set((site.worldElements ?? []).map((e) => e.map))].flatMap((id) => pairs(src(id)).filter((p) => flags.has(p.flag)))];
      expect(missing(all)).toEqual([]);
    });
  }

  it('the A1 site maps have 11 pairs (4 levers, the grotto windlass and the lamp, 2 slabs, the false wall and the grotto raft, the plate)', () => {
    const roles = SITES.sites.filter((s) => s.region === 'a1').flatMap((s) => s.maps.flatMap((m) => pairs(src(m.id))));
    expect(roles.map((p) => p.role).sort()).toEqual(['lever', 'lever', 'lever', 'lever', 'lever', 'lever', 'patch', 'patch', 'patch', 'patch', 'plate']);
  });

  it('RED: a lever with no on art, a bare-tile plate, a cold lamp', () => {
    const lever = { x: 4, y: 3, parts: [['cs1_wall_lever_up_0_0'], ['cs1_wall_lever_up_1_0']] };
    const map: SourceMap = { id: 'a1-t', objects: [lever, { x: 9, y: 9, parts: [['cs1_beacon_lamp_unlit_0_0']] }],
      inspect: [{ x: 4, y: 4, setFlag: 'CS99_A' }], sequences: [{ id: 's', cells: [[6, 6]], flag: 'CS99_B' }],
      ambient: [{ kind: 'flame', x: 9, y: 9, requiredFlag: 'CS99_C' }] };
    expect(missing(pairs(map)).map((p) => `${p.role} ${p.flag} ${p.off} ${p.on}`)).toEqual([
      'lever CS99_A cs1_wall_lever_up null', 'plate CS99_B null null', 'lamp CS99_C cs1_beacon_lamp_unlit null']);
    const drawn: SourceMap = { ...map, objects: [...map.objects!, { x: 6, y: 6, parts: [['cs1_pressure_plate_raised_0_0']] }], patches: [
      { id: 'a', flag: 'CS99_A', cells: [[4, 3]], objects: [{ x: 4, y: 3, parts: [['cs1_wall_lever_down_0_0']] }] },
      { id: 'b', flag: 'CS99_B', cells: [[6, 6]], objects: [{ x: 6, y: 6, parts: [['cs1_pressure_plate_sunk_0_0']] }] },
      { id: 'c', flag: 'CS99_C', cells: [[9, 9]], objects: [{ x: 9, y: 9, parts: [['cs1_beacon_lamp_lit_0_0']] }] }] };
    expect(missing(pairs(drawn))).toEqual([]);
  });
});
