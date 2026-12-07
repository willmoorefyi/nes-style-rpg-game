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
