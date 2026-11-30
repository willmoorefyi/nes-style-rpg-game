/**
 * Pass CG-5 (docs/CLASSIC_GAPS_PLAN.md 8): every compiled map resolves to a track of the audio manifest, and the NES
 * groupings hold (facts §9): castles, the volcano group, the cave group, the dungeon group, the temple group, the sky
 * castle and the past temple each share one track; towns, shops and inns keep theirs.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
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
});
