/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 3.2 G1, 4.1): the Classic sites as the verifier sees them. `sites.yaml` is read
 * through the input log (it is in the mutation cache's fingerprint) and gives the site maps the verifier skips: they
 * are left out of `QuestWorld.maps`, so the catalog, the generic mutation elements and the place expansion never see
 * them, and a transition into one is a dead end (`arrivalOf` returns null). The site's elements on non-site maps
 * (`worldElements`) stay in the world and are proved by the `CS-W` rows (questMutateRows.ts).
 */
import { join } from 'node:path';
import { SITE_FLAG } from '../core/GameFlags.js';
import { validateSitesData } from '../core/schemaValidationSites.js';
import type { SiteData, SitesData, SiteWorldElement } from '../types/index.js';
import type { InputLog } from './questInputs.js';

export const SITES_FILE = 'assets/data/sites.yaml';

/** sites.yaml from the repository (an absent file is recorded and reads as no sites). */
export function loadSites(root: string, log: InputLog): SitesData {
  const p = join(root, SITES_FILE);
  return log.probe(p) ? validateSitesData(log.read(p)) : { sites: [] };
}

/** Every map id a site owns. */
export function siteMapIds(data: SitesData): Set<string> {
  return new Set(data.sites.flatMap((s) => s.maps.map((m) => m.id)));
}

/** The site that owns a map id, or null. */
export function siteOfMap(data: SitesData, mapId: string): SiteData | null {
  return data.sites.find((s) => s.maps.some((m) => m.id === mapId)) ?? null;
}

/** Every site element on a non-site map (plan 4.2 item 1). */
export function worldElements(data: SitesData): Array<SiteWorldElement & { site: string }> {
  return data.sites.flatMap((s) => (s.worldElements ?? []).map((e) => ({ ...e, site: s.id })));
}

/** The site number a site flag belongs to (`CS03_BEACON`, `CHEST_CS03_X` -> 3), or null for another flag. */
export function siteNumberOf(flag: string): number | null {
  if (!SITE_FLAG.test(flag)) return null;
  return Number(flag.replace(/^CHEST_/, '').slice(2, 4));
}
