/**
 * Pass CG-5 (docs/CLASSIC_GAPS_PLAN.md 8): every compiled map resolves to a track of the audio manifest, and the NES
 * groupings hold (facts §9): castles, the volcano group, the cave group, the dungeon group, the temple group, the sky
 * castle and the past temple each share one track; towns, shops and inns keep theirs. Music tranche 8: every map of a
 * Classic site plays the track the plan's table (docs/MUSIC_PLAN.md 13) gives its site.
 */
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { trackFor, type MusicTable } from '../../src/scenes/exploration/fieldMusic.js';
import type { MapData } from '../../src/types/index.js';

const TABLE = parse(readFileSync('assets/data/music-map.yaml', 'utf-8')) as MusicTable;
const MUSIC = (JSON.parse(readFileSync('assets/data/audio-manifest.json', 'utf-8')) as { music: Record<string, string> }).music;
const IDS = parse(readFileSync('assets/maps/ai/index.yaml', 'utf-8')) as string[];
const map = (id: string): MapData => parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as MapData;

describe('CG-5: the music map', () => {
  it('every track the table names is in the audio manifest', () => {
    for (const t of [...Object.values(TABLE.vehicles), ...TABLE.maps.map((r) => r.track)]) expect(t in MUSIC, t).toBe(true);
  });

  it('every compiled map resolves to a manifest track', () => {
    for (const id of IDS) expect(trackFor(TABLE, id, 'walking', map(id).music) in MUSIC, id).toBe(true);
  });

  it('the NES groups share one track each; towns and shops keep their own', () => {
    const group = (re: RegExp): Set<string> => new Set(IDS.filter((id) => re.test(id))
      .map((id) => trackFor(TABLE, id, 'walking', map(id).music)));
    expect(group(/^(cavern-earth|gurgu)-|^giant-tunnel$/)).toEqual(new Set(['volcano']));
    expect(group(/^ice-cavern-|^waterfall-cave$|^dwarf-hall$|^matoya-cave$/)).toEqual(new Set(['cave']));
    expect(group(/^marsh-cave-|^mirage-/)).toEqual(new Set(['dungeon']));
    expect(group(/^temple-of-fiends$|^sea-shrine-/)).toEqual(new Set(['temple']));
    expect(group(/^sky-castle-/)).toEqual(new Set(['sky']));
    expect(group(/^past-/)).toEqual(new Set(['past']));
    expect(group(/^(cornelia|elfheim)-castle|^western-keep-|^citadel-/)).toEqual(new Set(['castle']));
    expect(trackFor(TABLE, 'cornelia', 'walking', map('cornelia').music)).toBe('town');
  });

  // Music tranche 4 (docs/MUSIC_PLAN.md 4): each town family has its own track; its shops and inn keep `shop`.
  const SHOP = /-(inn|shop|black-magic|white-magic)$/;
  const tracksOf = (ids: string[]): Set<string> => new Set(ids.map((id) => trackFor(TABLE, id, 'walking', map(id).music)));
  const FAMILIES: Array<[string, string]> = [
    ['cornelia', 'town'], ['pravoka', 'town'], ['elfheim', 'town_elf'], ['melmond', 'town_blight'],
    ['crescent', 'town_far'], ['onrac', 'town_far'], ['gaia', 'town_far'], ['lufenia', 'town_far'],
  ];

  it.each(FAMILIES)('the %s maps play %s, their shops and inn play shop, a castle plays castle', (family, track) => {
    const all = IDS.filter((id) => id === family || id.startsWith(`${family}-`));
    const castle = all.filter((id) => id.startsWith(`${family}-castle`));
    const shops = all.filter((id) => SHOP.test(id));
    // music tranche 9: Cornelia's wayside shrine is a sacred place and plays `crystal` (tests/data/storyCues.test.ts)
    const town = all.filter((id) => !castle.includes(id) && !shops.includes(id) && id !== 'cornelia-house-shrine');
    expect(town).toContain(family);
    expect(town.length, 'houses').toBeGreaterThan(1);
    expect(tracksOf(town)).toEqual(new Set([track]));
    expect(shops.length, 'shops').toBeGreaterThanOrEqual(3);
    expect(tracksOf(shops)).toEqual(new Set(['shop']));
    if (castle.length) expect(tracksOf(castle)).toEqual(new Set(['castle']));
  });

  it('the three town tracks of tranche 4 are in the manifest, built, and the shop rows change no map', () => {
    for (const id of ['town_elf', 'town_blight', 'town_far']) {
      expect(MUSIC[id], id).toBe(`assets/audio/music/${id}.ogg`);
      expect(existsSync(`assets/audio/music/${id}.ogg`), id).toBe(true);
    }
    for (const id of IDS.filter((i) => SHOP.test(i))) expect(map(id).music, id).toBe('shop');
  });
  // Music tranche 8 (docs/MUSIC_PLAN.md 13): one track a Classic site. The table is the plan's; a site with no row of
  // music-map.yaml (the Hermit's Hut) keeps its maps' own track.
  const SITE_TRACKS: Record<string, string> = {
    cs01: 'site_grave', cs02: 'site_grave', cs05: 'site_grave', cs10: 'site_grave', cs22: 'site_grave', cs25: 'site_grave',
    cs04: 'site_wild', cs06: 'site_wild', cs07: 'site_wild', cs11: 'site_wild', cs13: 'site_wild', cs17: 'site_wild',
    cs20: 'site_wild', cs21: 'site_wild', cs27: 'site_wild',
    cs03: 'site_works', cs09: 'site_works', cs12: 'site_works', cs16: 'site_works', cs19: 'site_works', cs23: 'site_works',
    cs24: 'site_works', cs28: 'site_works',
    cs08: 'cave', cs15: 'cave', cs26: 'cave', cs14: 'volcano', cs18: 'town',
  };
  const SITES = (parse(readFileSync('assets/data/sites.yaml', 'utf-8')) as { sites: Array<{ id: string; name: string; maps: Array<{ id: string }> }> }).sites;
  const SITE_MAPS = new Set(SITES.flatMap((s) => s.maps.map((m) => m.id)));

  it('every Classic site has a track in the table, and the three site tracks are each used', () => {
    expect(SITES.map((s) => s.id).sort()).toEqual(Object.keys(SITE_TRACKS).sort());
    for (const id of ['site_grave', 'site_wild', 'site_works']) {
      expect(MUSIC[id], id).toBe(`assets/audio/music/${id}.ogg`);
      expect(Object.values(SITE_TRACKS), id).toContain(id);
    }
  });

  it.each(SITES.map((s) => [s.id, s.name, s] as const))('%s (%s): every map of the site plays its assigned track', (id, _name, site) => {
    expect(site.maps.length).toBeGreaterThan(0);
    for (const m of site.maps) {
      expect(IDS, m.id).toContain(m.id);
      expect(trackFor(TABLE, m.id, 'walking', map(m.id).music), m.id).toBe(SITE_TRACKS[id]);
    }
  });

  it('a site row takes site maps only: no other map plays a site track, and no site map still plays dungeon', () => {
    for (const id of IDS) {
      const track = trackFor(TABLE, id, 'walking', map(id).music);
      if (track.startsWith('site_')) expect(SITE_MAPS.has(id), id).toBe(true);
      if (SITE_MAPS.has(id)) expect(track, id).not.toBe('dungeon');
    }
    const siteRows = TABLE.maps.filter((r) => r.track.startsWith('site_'));
    for (const row of siteRows) {
      const re = new RegExp(`^${row.glob.replace(/\*/g, '.*')}$`);
      expect(IDS.some((id) => re.test(id)), row.glob).toBe(true);
    }
  });
});
