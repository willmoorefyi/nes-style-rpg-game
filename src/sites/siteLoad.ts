/**
 * The site solver's repository loader (docs/CLASSIC_SITES_PLAN.md 4.3): sites.yaml, each site's compiled maps
 * (`assets/maps/ai/<id>.yaml`), the entrances of the maps its doors open onto, and the start state of its band (the
 * ancestors' grants of the band's first stage, read straight from quest.yaml, plus the site's `needs`). Not in the
 * verifier's closure.
 */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parse } from 'yaml';
import { validateMapData } from '../core/schemaValidation.js';
import { validateQuestData } from '../core/schemaValidationQuest.js';
import { validateSitesData } from '../core/schemaValidationSites.js';
import { ancestorsOf } from '../progression/questData.js';
import type { MapData, QuestData, SiteData, SitesData } from '../types/index.js';
import type { SiteSolverInput } from './siteSolver.js';

const readYaml = (p: string): unknown => parse(readFileSync(p, 'utf-8'));

export interface SiteRepo {
  sites: SitesData;
  quest: QuestData;
  map: (id: string) => MapData | null;
}

export function loadSiteRepo(root = process.cwd()): SiteRepo {
  const cache = new Map<string, MapData | null>();
  const map = (id: string): MapData | null => {
    if (!cache.has(id)) {
      const p = join(root, 'assets/maps/ai', `${id}.yaml`);
      cache.set(id, existsSync(p) ? validateMapData(readYaml(p)) : null);
    }
    return cache.get(id)!;
  };
  return {
    sites: validateSitesData(readYaml(join(root, 'assets/data/sites.yaml'))),
    quest: validateQuestData(readYaml(join(root, 'assets/data/quest.yaml'))),
    map,
  };
}

/** The band's start: the grants of every ancestor of its first stage, plus the site's `needs` (flags or items). */
export function bandStart(repo: Pick<SiteRepo, 'sites' | 'quest'>, site: SiteData): { flags: string[]; items: string[] } {
  const band = repo.sites.bands?.[site.band];
  const first = band?.stages[0];
  const stages = new Map(repo.quest.stages.map((s) => [s.id, s]));
  const flags = new Set<string>();
  const items = new Set<string>();
  for (const id of first ? ancestorsOf(stages, first) : []) {
    const s = stages.get(id)!;
    s.grants.flags.forEach((f) => flags.add(f));
    s.grants.items.forEach((i) => items.add(i));
  }
  for (const n of site.needs ?? []) (/^[A-Z0-9_]+$/.test(n) ? flags : items).add(n);
  return { flags: [...flags].sort(), items: [...items].sort() };
}

/** CS-7 M10: a herd NPC stands on every one of its placements at once for the solver, so no placement can be the
 *  one that closes a route (`fieldRulesHerd`). */
export function herdBlocked(map: MapData): MapData {
  if (!map.npcs.some((n) => n.placements)) return map;
  const npcs = map.npcs.flatMap((n) => (n.placements ?? [[n.x, n.y]]).map(([x, y], i) =>
    i === 0 ? { ...n, x, y } : { ...n, id: `${n.id}@${i}`, x, y }));
  return { ...map, npcs };
}

/** The solver's input for one site (null with the reason when one of its maps is not compiled). */
export function solverInput(repo: SiteRepo, site: SiteData): SiteSolverInput | string {
  const maps = new Map<string, MapData>();
  for (const m of site.maps) {
    const d = repo.map(m.id);
    if (!d) return `${m.id} is not compiled`;
    maps.set(m.id, herdBlocked(d));
  }
  const start = bandStart(repo, site);
  return {
    site, maps, ...start, bossCheck: true,
    outsideEntrances: (id) => {
      const m = repo.map(id);
      return m ? new Set(Object.keys(m.entrances ?? {})) : null;
    },
  };
}
