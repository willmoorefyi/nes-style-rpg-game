/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md D-CS8, 6): every enemy of a site map's table is one its band already fights
 * (the tables of the band's stages and the stages before them: their maps' tables and their world zones, plus the
 * world map's default table; decision CS-L3 of the implementation log, `layouts/sites/site_tables.band_pool`), or a
 * `tableExceptions` entry of its site with a reason. Each site table has the original's five rows (3, 2, 2, 2, 1).
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { globMatch } from '../../src/progression/questData.js';
import type { EncounterEntry } from '../../src/types/index.js';
import { compiled, compiledIds, SITE_MAP_IDS, SITES } from '../helpers/sitesRepo.js';

const QUEST = parse(readFileSync('assets/data/quest.yaml', 'utf-8')) as { stages: { id: string; maps: string[]; zones: string[] }[] };
const enemiesOf = (es: EncounterEntry[] | undefined): string[] =>
  (es ?? []).flatMap((e) => [...(e.groups ?? []).map((g) => g.id), ...(e.enemies ?? [])]);
const WORLD = compiled('overworld');
const IDS = compiledIds().filter((id) => !SITE_MAP_IDS.has(id));

function bandPool(stages: string[]): Set<string> {
  const order = QUEST.stages.map((s) => s.id);
  const last = Math.max(...stages.map((s) => order.indexOf(s)));
  const out = new Set(enemiesOf(WORLD.encounters));
  for (const s of QUEST.stages.slice(0, last + 1)) {
    for (const g of s.maps) for (const id of IDS.filter((i) => globMatch(i, g))) enemiesOf(compiled(id).encounters).forEach((e) => out.add(e));
    for (const z of s.zones) {
      const [map, zid] = z.split(':');
      if (map === 'overworld') enemiesOf(WORLD.encounterZones?.find((x) => x.id === zid)?.encounters).forEach((e) => out.add(e));
    }
  }
  return out;
}

describe('site tables (D-CS8)', () => {
  for (const s of SITES.sites) {
    it(`${s.id}: every table enemy is in its band's pool or a listed exception`, () => {
      const pool = bandPool(SITES.bands![s.band].stages);
      const ex = new Set((s.tableExceptions ?? []).map((e) => e.enemy));
      const used = new Set<string>();
      for (const m of s.maps) {
        const t = compiled(m.id).encounters ?? [];
        if (compiled(m.id).encounterChance) expect(t.map((e) => e.weight)).toEqual([3, 2, 2, 2, 1]);
        enemiesOf(t).forEach((e) => used.add(e));
      }
      expect([...used].filter((e) => !pool.has(e) && !ex.has(e)).sort()).toEqual([]);
      expect([...ex].filter((e) => !used.has(e) || pool.has(e)), 'an exception that is not needed').toEqual([]);
      for (const e of s.tableExceptions ?? []) expect(e.reason.length).toBeGreaterThan(10);
    });
  }
});
