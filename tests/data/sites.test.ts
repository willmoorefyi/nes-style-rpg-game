/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 3.2 G1, D-CS2, D-CS3, D-CS11, D-CS12, D-CS18, 6): sites.yaml is valid, its ids
 * and flags follow D-CS2, every door is on its map, every site map is compiled with the common recipe (the NOTE, the
 * chance, canSave, no camp, an exit, its door as the ground floor's first transition), its anchors are named
 * entrances, and the site-only fields appear on site maps only (with a RED fixture).
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { SITE_FLAG } from '../../src/core/GameFlags.js';
import { siteFieldsOf, validateSitesData } from '../../src/core/schemaValidationSites.js';
import { globMatch } from '../../src/progression/questData.js';
import { designNote, sourceText } from '../quest/questMaps.js';
import { CLASSIC_MAP_IDS, compiled, compiledIds, SITE_MAP_IDS, SITES, sourceRaw } from '../helpers/sitesRepo.js';

const QUEST = parse(readFileSync('assets/data/quest.yaml', 'utf-8')) as { stages: { maps: string[] }[]; towns: { maps: string[] }[] };
const GLOBS = [...QUEST.stages.flatMap((s) => s.maps), ...QUEST.towns.flatMap((t) => t.maps)];

describe('sites.yaml (G1, D-CS3)', () => {
  it('validates, with unique numbered ids and its bands', () => {
    expect(SITES.sites.map((s) => s.id)).toEqual(['cs01', 'cs02', 'cs03', 'cs04', 'cs05', 'cs06', 'cs07', 'cs08', 'cs09', 'cs10', 'cs11', 'cs12', 'cs13', 'cs14', 'cs15', 'cs19', 'cs20', 'cs21', 'cs26', 'cs28', 'cs16', 'cs17', 'cs18', 'cs22', 'cs23', 'cs24', 'cs25', 'cs27']);
    expect(Object.keys(SITES.bands ?? {})).toEqual(['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7']);
  });

  it('RED: another site\'s flag, a bad id or a map listed twice is refused', () => {
    const base = parse(readFileSync('assets/data/sites.yaml', 'utf-8')) as { sites: Record<string, unknown>[] };
    const bad = structuredClone(base);
    bad.sites[0].needs = ['CS03_BEACON'];
    expect(() => validateSitesData(bad)).toThrow(/another site's flags/);
    const twice = structuredClone(base);
    (twice.sites[1].maps as unknown[]).push({ id: 'a1-erdrick-crypt-b1', band: 'B1', place: 'crypt' });
    expect(() => validateSitesData(twice)).toThrow(/listed twice/);
    const id = structuredClone(base);
    id.sites[0].id = 'site1';
    expect(() => validateSitesData(id)).toThrow(/cs<nn>/);
    const place = structuredClone(base);
    delete (place.sites[0].maps as Record<string, unknown>[])[0].place;
    expect(() => validateSitesData(place)).toThrow(/place type/);                  // CS-1L (L10)
    const clue = structuredClone(base);
    clue.sites[2].clues = [{ map: 'pravoka', says: 'beacon' }];
    expect(() => validateSitesData(clue)).toThrow(/npc or near/);                  // CS-1L (L5)
  });

  it('D-CS2: no site map id matches a stage or town glob of quest.yaml', () => {
    const hits = [...SITE_MAP_IDS].filter((id) => GLOBS.some((g) => globMatch(id, g)));
    expect(hits).toEqual([]);
  });

  it('every door is on its map: its transition into the site and the entrance the way out arrives at', () => {
    for (const s of SITES.sites) {
      for (const d of s.doors) {
        const m = compiled(d.map);
        expect(m.entrances?.[d.entrance], `${s.id} ${d.map} entrance ${d.entrance}`).toBeDefined();
        expect(m.transitions.some((t) => t.targetMap === d.target && t.targetEntrance === d.targetEntrance),
          `${s.id} ${d.map} -> ${d.target}`).toBe(true);
        if (d.kind === 'world') expect(m.spots?.[d.spot!]?.at, `${s.id} spot ${d.spot}`).toEqual(m.entrances![d.entrance]);
        else expect(d.spot).toBeUndefined();
        for (const f of d.reachNeeds ?? []) expect(SITE_FLAG.test(f)).toBe(true);
      }
    }
  });
});

describe('the site maps (plan 6, D-CS11, D-CS12)', () => {
  const rows = SITES.sites.flatMap((s) => s.maps.map((m) => ({ site: s, id: m.id })));

  it.each(rows.map((r) => [r.id, r] as const))('%s: compiled, with the NOTE, the chance, canSave, no camp and an exit', (id, r) => {
    const m = compiled(id);
    expect(designNote(sourceText(id)!).errors).toEqual([]);
    expect([0, 8]).toContain(m.encounterChance);
    expect(m.canSave).toBe(true);
    expect(m.camp).toBeFalsy();
    expect(m.exit && compiled(m.exit.map).entrances?.[m.exit.entrance]).toBeDefined();
    expect(r.site.doors.some((d) => d.map === m.exit!.map && d.entrance === m.exit!.entrance)).toBe(true);
  });

  it('a door floor\'s first transition is a door out of the site', () => {
    for (const s of SITES.sites) {
      for (const d of s.doors) {
        const first = compiled(d.target).transitions[0];
        expect(SITE_MAP_IDS.has(first.targetMap), `${d.target}'s first transition`).toBe(false);
      }
    }
  });

  it('every anchor is a named entrance of one of its site\'s maps, and every map anchor is listed', () => {
    for (const s of SITES.sites) {
      const named = s.maps.flatMap((m) => Object.keys(compiled(m.id).entrances ?? {}).filter((e) => e.includes('_anchor_')));
      expect(named.sort()).toEqual([...(s.anchors ?? [])].sort());
      for (const a of s.anchors ?? []) expect(a.startsWith(`${s.id}_anchor_`)).toBe(true);
    }
  });
});

describe('site-only fields (D-CS18)', () => {
  it('appear on site maps only (a converted classic map may carry the water shimmer, display only: CS-L196)', () => {
    const extra = (id: string) => (CLASSIC_MAP_IDS.has(id) ? new Set(['water']) : new Set<string>());
    const bad = compiledIds().filter((id) => !SITE_MAP_IDS.has(id))
      .map((id) => [id, siteFieldsOf(compiled(id) as unknown as Record<string, unknown>).filter((k) => !extra(id).has(k))] as const)
      .filter(([, ks]) => ks.length).map(([id, ks]) => `${id}: ${ks.join(', ')}`);
    expect(bad).toEqual([]);
  });

  it('RED: a gold chest and a lever on a non-site map are found', () => {
    const m = sourceRaw('marsh-cave-b1');
    (m.npcs as Record<string, unknown>[])[0].chestGold = 50;
    (m.inspect as Record<string, unknown>[])[0].setFlag = 'CANAL_OPEN';
    expect(siteFieldsOf(m)).toEqual(['inspect.setFlag', 'npcs.chestGold']);
  });
});
