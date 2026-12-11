/**
 * CS-1L, lesson L10 (docs/CLASSIC_SITES_PLAN.md 18): materials are chosen by place type. Every site map in sites.yaml
 * names its `place`, a type of `layouts/sites/site_places.json`; every interior ground the map draws (`_` floor, `-`
 * floor_stone, `+` carpet, `%` rubble, `W` in_wall_top, `F` in_wall_face) has an explicit material whose `from` is on
 * that type's floor or wall list, and every prop it places is common or on the type's prop list. RED fixtures: a house
 * floored with crypt slate, a tower with a sarcophagus, a type nobody defined.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CLASSIC_MAPS, SITES, sourceRaw } from '../helpers/sitesRepo.js';

type Place = { floors: string[]; walls: string[]; props: string[] };
const POLICY = JSON.parse(readFileSync('assets-src/tools/layouts/sites/site_places.json', 'utf-8')) as
  { common: string[]; types: Record<string, Place> };
const GROUND: Record<string, [string, 'floors' | 'walls']> = { '_': ['floor', 'floors'], '-': ['floor_stone', 'floors'],
  '+': ['carpet', 'floors'], '%': ['rubble', 'floors'], W: ['in_wall_top', 'walls'], F: ['in_wall_face', 'walls'] };

type Src = { ground: string; materials?: Record<string, { from: string }>; objects?: { parts?: (string | null)[][] }[] };

const kindOf = (o: { parts?: (string | null)[][] }): string => {
  const first = (o.parts ?? []).flat().find((p): p is string => !!p);
  return first ? first.replace(/(_\d+)+$/, '') : '?';
};

/** The map's departures from its place type (empty when it is built from the type's lists). */
function materialErrors(place: string, src: Src): string[] {
  const t = POLICY.types[place];
  if (!t) return [`unknown place type ${place}`];
  const out: string[] = [];
  const used = new Set(src.ground.replace(/\n/g, ''));
  for (const [ch, [name, list]] of Object.entries(GROUND)) {
    if (!used.has(ch)) continue;
    const m = src.materials?.[name];
    if (!m) out.push(`${name} (${ch}) has no material of the ${place}'s`);
    else if (!t[list].includes(m.from)) out.push(`${name} from ${m.from} is not a ${place} ${list === 'floors' ? 'floor' : 'wall'}`);
  }
  for (const k of new Set((src.objects ?? []).map(kindOf))) {
    if (!POLICY.common.includes(k) && !t.props.includes(k)) out.push(`prop ${k} does not belong in a ${place}`);
  }
  return out;
}

describe('L10: materials by place type', () => {
  for (const site of SITES.sites) {
    for (const m of site.maps) {
      it(`${m.id} (${m.place})`, () => {
        expect(materialErrors(m.place, sourceRaw(m.id) as unknown as Src)).toEqual([]);
      });
    }
  }
  for (const m of CLASSIC_MAPS) {           // the converted classic dungeons (CS-L196)
    it(`${m.id} (${m.place}, classic)`, () => {
      expect(materialErrors(m.place, sourceRaw(m.id) as unknown as Src)).toEqual([]);
    });
  }

  it('the A1 place types', () => {
    expect(Object.fromEntries(SITES.sites.filter((s) => s.region === 'a1').flatMap((s) => s.maps.map((m) => [m.id, m.place])))).toEqual({
      'a1-erdrick-crypt-b1': 'crypt', 'a1-erdrick-crypt-b2': 'crypt', 'a1-rotting-row': 'house', 'a1-rotting-row-b1': 'cellar',
      'a1-lighthouse-1f': 'tower', 'a1-lighthouse-2f': 'tower', 'a1-lighthouse-3f': 'tower', 'a1-lighthouse-grotto': 'sea_cave',
      'a1-cove-b1': 'sea_cave', 'a1-cove-b2': 'sea_cave', 'a1-howling-hollow': 'den', 'a1-howling-hollow-b1': 'den' });
  });

  it('RED: a house floored with crypt slate, a tower with a sarcophagus, an unknown type', () => {
    const house: Src = { ground: '___\nWWW\n', materials: { floor: { from: 'ar_temple_floor_cool' }, in_wall_top: { from: 'cs2t_house_ceiling' } } };
    expect(materialErrors('house', house)).toEqual(['floor from ar_temple_floor_cool is not a house floor']);
    expect(materialErrors('house', { ...house, materials: { in_wall_top: { from: 'cs2t_house_ceiling' } } })).toEqual(["floor (_) has no material of the house's"]);
    const tower: Src = { ground: '---\n', materials: { floor_stone: { from: 'cs2t_tower_floor' } }, objects: [{ parts: [['cs1_sarcophagus_0_0'], ['cs1_sarcophagus_1_0']] }] };
    expect(materialErrors('tower', tower)).toEqual(['prop cs1_sarcophagus does not belong in a tower']);
    expect(materialErrors('crypt', { ...tower, objects: [] })).toEqual(['floor_stone from cs2t_tower_floor is not a crypt floor']);
    expect(materialErrors('palace', tower)).toEqual(['unknown place type palace']);
  });
});
