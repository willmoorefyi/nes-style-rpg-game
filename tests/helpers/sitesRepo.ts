/** Pass CS test helpers: sites.yaml, the compiled and source maps of the sites, every other compiled map. */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { validateSitesData } from '../../src/core/schemaValidationSites.js';
import type { MapData, SitesData } from '../../src/types/index.js';

export const SITES: SitesData = validateSitesData(parse(readFileSync('assets/data/sites.yaml', 'utf-8')));
export const SITE_MAP_IDS = new Set(SITES.sites.flatMap((s) => s.maps.map((m) => m.id)));

export function compiled(id: string): MapData {
  return parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as MapData;
}

export function sourceRaw(id: string): Record<string, unknown> {
  return parse(readFileSync(`assets-src/maps/${id}.yaml`, 'utf-8')) as Record<string, unknown>;
}

export function sourceExists(id: string): boolean {
  return existsSync(`assets-src/maps/${id}.yaml`);
}

/** Every compiled map id (the game's index). */
export function compiledIds(): string[] {
  return readdirSync('assets/maps/ai').filter((f) => f.endsWith('.yaml') && f !== 'index.yaml').map((f) => f.slice(0, -5)).sort();
}

/**
 * Playtest fix 4 (CS-L196): the classic (main-quest) dungeon maps rebuilt on the site construction path
 * (`layouts/classic/classic_floor.py` `ClassicFloor`), each with its place type of `layouts/sites/site_places.json`. The
 * site construction tests (siteCraft, siteCraft2, siteProps, siteEdges, siteTextures, siteMaterials) run on these too,
 * and `tests/data/classicPins.test.ts` diffs their pinned cells. A tranche that converts a dungeon appends its rows.
 */
export const CLASSIC_MAPS: ReadonlyArray<{ id: string; place: string }> = [
  { id: 'ice-cavern-b1', place: 'ice_cave' },
  { id: 'ice-cavern-b2', place: 'ice_cave' },
  { id: 'ice-cavern-b3', place: 'ice_cave' },
];
export const CLASSIC_MAP_IDS = new Set(CLASSIC_MAPS.map((m) => m.id));
/**
 * The classic dungeon maps (ff1-travel.yaml's dungeon rows, plus Cardia Deep) not converted yet: a list that only
 * shrinks; a tranche moves its maps from here into CLASSIC_MAPS (classicPins.test.ts checks the two cover them all).
 */
export const CLASSIC_PENDING: ReadonlySet<string> = new Set([
  'temple-of-fiends', 'matoya-cave', 'western-keep-1f', 'western-keep-2f', 'marsh-cave-b1', 'marsh-cave-b2',
  'marsh-cave-b3', 'dwarf-hall', 'cavern-earth-b1', 'cavern-earth-b2', 'cavern-earth-b3', 'cavern-earth-b4',
  'cavern-earth-b5', 'giant-tunnel', 'sage-cave', 'gurgu-b1', 'gurgu-b2', 'gurgu-b3', 'gurgu-b4', 'gurgu-b5',
  'citadel-1f', 'citadel-2f', 'citadel-3f', 'waterfall-cave', 'sea-shrine-b1', 'sea-shrine-b2', 'sea-shrine-b3',
  'sea-shrine-b4', 'sea-shrine-b5', 'mirage-1f', 'mirage-2f', 'mirage-3f', 'sky-castle-1f', 'sky-castle-2f',
  'sky-castle-3f', 'sky-castle-4f', 'sky-castle-5f', 'past-temple-1', 'past-temple-2', 'past-temple-3',
  'past-temple-4', 'past-temple-5', 'past-chaos', 'cardia-deep',
]);
/** Every map on the site construction path: the Classic sites' and the converted classic dungeons'. */
export const BUILT_MAP_IDS = new Set([...SITE_MAP_IDS, ...CLASSIC_MAP_IDS]);
/** Every built map with its place type. */
export const BUILT_MAPS: ReadonlyArray<{ id: string; place: string }> = [
  ...SITES.sites.flatMap((s) => s.maps.map((m) => ({ id: m.id, place: m.place as string }))), ...CLASSIC_MAPS];
