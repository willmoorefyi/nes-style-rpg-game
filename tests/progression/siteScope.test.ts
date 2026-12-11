/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 4.1, 4.2 items 3 and 4): the verifier's scope of the Classic sites. Site maps
 * are left out of `QuestWorld.maps` (so the catalog, the generic mutation elements and the place expansion never see
 * them); no site flag is relevant to the search but a listed world element's; a site added to and removed from the
 * world leaves the catalog unchanged; and the excuse rule of the site elements, with its RED fixtures (an ordinary
 * dock is never excused; a site door gated by a story flag is).
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { SITE_FLAG } from '../../src/core/GameFlags.js';
import { buildCatalog } from '../../src/progression/questCatalog.js';
import { buildQuestWorld, loadQuestWorld, type QuestWorld } from '../../src/progression/questData.js';
import { siteExcuse } from '../../src/progression/questMutateGeneric.js';
import type { MutElement } from '../../src/progression/questMutateOps.js';
import { worldElements } from '../../src/progression/questSites.js';
import type { MapData } from '../../src/types/index.js';

const world = loadQuestWorld();
const el = (over: Partial<MutElement>): MutElement => ({ map: 'overworld', kind: 'dock', at: [0, 0], label: 'x', key: 'x',
  reads: [], apply: (w) => w, ...over });

describe('site maps are outside the verifier (4.1)', () => {
  it('no site map is in the world; every one is loaded as a site map', () => {
    const ids = world.sites.sites.flatMap((s) => s.maps.map((m) => m.id));
    expect(ids.length).toBe(88);                     // CS-1's 12 + CS-2's 10 + CS-3's 11 + CS-4's 10 (round 4: the glen's homes) + CS-5's 8 (round 4: the hermit's cellar, CS-L182) + CS-6's 17 + CS-7's 20
    for (const id of ids) {
      expect(world.maps.has(id)).toBe(false);
      expect(world.siteMaps.has(id)).toBe(true);
    }
    expect(world.missingMaps.filter((m) => ids.includes(m))).toEqual([]);
  });

  it('no site flag is relevant but a listed world element\'s; no catalog event lies on a site map', () => {
    const cat = buildCatalog(world);
    const allowed = new Set(worldElements(world.sites).map((e) => e.flag));
    expect([...cat.relevantFlags].filter((f) => SITE_FLAG.test(f) && !allowed.has(f))).toEqual([]);
    for (const [id, fl] of cat.mapFlags) {
      expect(fl.filter((f) => SITE_FLAG.test(f) && !(id === 'overworld' && allowed.has(f))), id).toEqual([]);
    }
    expect(cat.events.filter((e) => world.siteMaps.has(e.map))).toEqual([]);
  });

  it('a site added and removed leaves the catalog unchanged', () => {
    const maps = [...world.maps.values()];
    const input = { quest: parse(readFileSync('assets/data/quest.yaml', 'utf-8')) as unknown, cutscenes: [...world.cutscenes].map(([id, steps]) => ({ id, steps })), items: [] };
    const base = buildQuestWorld({ ...input, maps, sites: { sites: [] } });
    const fake: MapData = { ...world.siteMaps.get('a1-erdrick-crypt-b1')!, id: 'a1-test-site' };
    const added = buildQuestWorld({ ...input, maps: [...maps, fake], sites: { sites: [{ ...world.sites.sites[0], id: 'cs99', number: 99,
      maps: [{ id: 'a1-test-site', band: 'B1', place: 'crypt' }] }] } });
    const ids = (w: QuestWorld): string[] => buildCatalog(w).events.map((e) => e.id).sort();
    expect(ids(added)).toEqual(ids(base));
  });
});

describe('the excuse rule (4.2 item 3)', () => {
  const fakeWorld = (requiredFlag?: string): Pick<QuestWorld, 'sites' | 'maps'> => ({ sites: world.sites, maps: new Map([['overworld', {
    ...world.maps.get('overworld')!, transitions: [{ x: 3, y: 4, targetMap: 'a1-erdrick-crypt-b1', targetEntrance: 'arrival',
      ...(requiredFlag ? { requiredFlag } : {}) }] } as MapData]]) });

  it('RED: an ordinary dock removal is not excused', () => {
    expect(siteExcuse(world, el({ kind: 'dock', label: 'overworld dock a1_pravoka removed' }))).toBeNull();
  });

  it('a site door gated by a story flag is excused (a door into a site map)', () => {
    const r = siteExcuse(fakeWorld('CANAL_OPEN'), el({ kind: 'transition', at: [3, 4], reads: ['CANAL_OPEN'] }));
    expect(r).toMatch(/door into the site map a1-erdrick-crypt-b1/);
  });

  it('a listed world element and an element reading only site flags are excused; a mixed one is not', () => {
    expect(siteExcuse(world, el({ kind: 'patch', label: 'overworld patch a1_cs03_causeway forced on', reads: ['CS03_BEACON'] }))).toMatch(/listed/);
    expect(siteExcuse(world, el({ kind: 'gate', reads: ['CS05_LAMP'] }))).toMatch(/only site flags/);
    expect(siteExcuse(world, el({ kind: 'gate', reads: ['CS05_LAMP', 'CANAL_OPEN'] }))).toBeNull();
  });
});
