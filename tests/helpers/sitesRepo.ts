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
  // classic pass tranche A (CS-L220..CS-L239): the Western Keep, the Marsh Cave and Matoya's cave
  { id: 'matoya-cave', place: 'cave_dwelling' },
  { id: 'western-keep-1f', place: 'keep_ruin' },
  { id: 'western-keep-2f', place: 'keep_ruin' },
  { id: 'marsh-cave-b1', place: 'marsh_bog' },
  { id: 'marsh-cave-b2', place: 'marsh_bog' },
  { id: 'marsh-cave-b3', place: 'marsh_bog' },
  // classic pass tranche B (CS-L240..CS-L259): the Cavern of Earth, the Giant's Tunnel and Sarda's cave
  { id: 'cavern-earth-b1', place: 'earth_cave' },
  { id: 'cavern-earth-b2', place: 'earth_cave' },
  { id: 'cavern-earth-b3', place: 'earth_cave' },
  { id: 'cavern-earth-b4', place: 'earth_deep' },
  { id: 'cavern-earth-b5', place: 'earth_deep' },
  { id: 'giant-tunnel', place: 'earth_cave' },
  { id: 'sage-cave', place: 'cave_dwelling' },
  // classic pass tranche C (CS-L260..CS-L279): the Ice Cavern B3 approach, Gurgu, the Citadel, Cardia Deep
  { id: 'gurgu-b1', place: 'volcano' },
  { id: 'gurgu-b2', place: 'volcano' },
  { id: 'gurgu-b3', place: 'volcano' },
  { id: 'gurgu-b4', place: 'volcano' },
  { id: 'gurgu-b5', place: 'volcano' },
  { id: 'citadel-1f', place: 'citadel' },
  { id: 'citadel-2f', place: 'citadel' },
  { id: 'citadel-3f', place: 'citadel' },
  { id: 'cardia-deep', place: 'dragon_warren' },
  // classic pass tranche D (CS-L280): the Waterfall Cave, the Sea Shrine, the Mirage Tower
  { id: 'waterfall-cave', place: 'waterfall_cave' },
  { id: 'sea-shrine-b1', place: 'sea_shrine' },
  { id: 'sea-shrine-b2', place: 'sea_shrine' },
  { id: 'sea-shrine-b3', place: 'sea_shrine' },
  { id: 'sea-shrine-b4', place: 'sea_shrine' },
  { id: 'sea-shrine-b5', place: 'sea_shrine' },
  { id: 'mirage-1f', place: 'mirage' },
  { id: 'mirage-2f', place: 'mirage' },
  { id: 'mirage-3f', place: 'mirage' },
  // classic pass tranche E (CS-L300..CS-L319): the Temple of Fiends, the Sky Castle, the Temple of the Past
  { id: 'temple-of-fiends', place: 'fiend_ruin' },
  { id: 'sky-castle-1f', place: 'sky_tech' },
  { id: 'sky-castle-2f', place: 'sky_tech' },
  { id: 'sky-castle-3f', place: 'sky_tech' },
  { id: 'sky-castle-4f', place: 'sky_tech' },
  { id: 'sky-castle-5f', place: 'sky_tech' },
  { id: 'past-temple-1', place: 'fiend_past' },
  { id: 'past-temple-2', place: 'fiend_past' },
  { id: 'past-temple-3', place: 'fiend_past' },
  { id: 'past-temple-4', place: 'fiend_past' },
  { id: 'past-temple-5', place: 'fiend_past' },
  { id: 'past-chaos', place: 'fiend_past' },
];
export const CLASSIC_MAP_IDS = new Set(CLASSIC_MAPS.map((m) => m.id));
/**
 * The classic dungeon maps (orig-travel.yaml's dungeon rows, plus Cardia Deep) not converted yet: a list that only
 * shrinks; a tranche moves its maps from here into CLASSIC_MAPS (classicPins.test.ts checks the two cover them all).
 */
export const CLASSIC_PENDING: ReadonlySet<string> = new Set([
  'dwarf-hall',
]);
/** Every map on the site construction path: the Classic sites' and the converted classic dungeons'. */
export const BUILT_MAP_IDS = new Set([...SITE_MAP_IDS, ...CLASSIC_MAP_IDS]);
/** Every built map with its place type. */
export const BUILT_MAPS: ReadonlyArray<{ id: string; place: string }> = [
  ...SITES.sites.flatMap((s) => s.maps.map((m) => ({ id: m.id, place: m.place as string }))), ...CLASSIC_MAPS];
