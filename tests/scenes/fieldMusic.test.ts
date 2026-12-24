/**
 * Pass CG-5 (docs/CLASSIC_GAPS_PLAN.md 8): the field's music resolver. The world map plays by vehicle (walking and
 * canoe the main theme, the ship and the airship their own), every other map by `assets/data/music-map.yaml` (the NES
 * tileset groups), else its own `music`. `frame` plays only when the resolved id changes; `override` (a cutscene's
 * music step) holds until the next free frame; `reset` replays after a battle or a menu.
 */
import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { FieldMusic, trackFor, type MusicTable } from '../../src/scenes/exploration/fieldMusic.js';

const TABLE = parse(readFileSync('assets/data/music-map.yaml', 'utf-8')) as MusicTable;

describe('CG-5: trackFor', () => {
  it.each([
    ['walking', 'overworld'], ['canoe', 'overworld'], ['ship', 'ship'], ['airship', 'airship'],
  ] as const)('the world map in %s mode plays %s', (mode, track) => {
    expect(trackFor(TABLE, 'overworld', mode, 'overworld')).toBe(track);
  });

  it.each([
    ['cornelia-castle-2f', 'castle'], ['citadel-3f', 'castle'], ['gurgu-b3', 'volcano'], ['cavern-earth-b1', 'volcano'],
    ['giant-tunnel', 'volcano'], ['ice-cavern-b2', 'cave'], ['dwarf-hall', 'cave'], ['matoya-cave', 'cave'],
    ['marsh-cave-b1', 'dungeon'], ['mirage-2f', 'dungeon'], ['temple-of-fiends', 'temple'], ['sea-shrine-b3', 'temple'],
    ['sky-castle-5f', 'sky'], ['past-temple-3', 'past'], ['past-chaos', 'past'],
  ])('%s plays %s (its NES tileset group)', (map, track) => {
    expect(trackFor(TABLE, map, 'walking', 'dungeon')).toBe(track);
  });

  it('a map no glob matches keeps its own music; with no table every map does', () => {
    expect(trackFor(TABLE, 'cornelia', 'walking', 'town')).toBe('town');
    expect(trackFor(TABLE, 'cornelia-weapon-shop', 'walking', 'shop')).toBe('shop');
    expect(trackFor(null, 'gurgu-b1', 'walking', 'dungeon')).toBe('dungeon');
    expect(trackFor(TABLE, 'pravoka', 'walking', undefined)).toBe('overworld');
  });
});

describe('CG-5: FieldMusic', () => {
  const make = () => {
    const play = vi.fn().mockResolvedValue(undefined);
    const fm = new FieldMusic({ play, loadYaml: async <T>() => TABLE as unknown as T });
    return { fm, play };
  };

  it('plays only when the resolved track changes: take-off, flight, landing', async () => {
    const { fm, play } = make();
    await fm.init();
    fm.frame('overworld', 'walking');
    fm.frame('overworld', 'walking');
    expect(play.mock.calls.map((c) => c[0])).toEqual(['overworld']);
    fm.frame('overworld', 'airship');
    fm.frame('overworld', 'airship');
    fm.frame('overworld', 'walking');
    expect(play.mock.calls.map((c) => c[0])).toEqual(['overworld', 'airship', 'overworld']);
  });

  it('a load in ship mode plays the ship track at its first frame', async () => {
    const { fm, play } = make();
    await fm.init();
    fm.frame('overworld', 'ship');
    expect(play).toHaveBeenLastCalledWith('ship');
  });

  it('a cutscene override holds; the next free frame brings the field track back; reset replays', async () => {
    const { fm, play } = make();
    await fm.init();
    fm.frame('cornelia-castle', 'walking');
    fm.override('opening');
    expect(play).toHaveBeenLastCalledWith('opening');
    fm.frame('cornelia-castle', 'walking');
    expect(play).toHaveBeenLastCalledWith('castle');
    fm.reset();
    fm.frame('cornelia-castle', 'walking');
    expect(play.mock.calls.filter((c) => c[0] === 'castle')).toHaveLength(3);
  });

  // Music tranche 9 (docs/MUSIC_PLAN.md 14): a cutscene's cue outlives the cutscene's own warp. The host here keeps a
  // track that is already playing, as AudioManager.playMusic does, so `started` is what the player hears begin.
  const scene = () => {
    const state = { running: false, current: '' };
    const started: string[] = [];
    const play = (id: string): void => { if (id !== state.current) { state.current = id; started.push(id); } };
    const fm = new FieldMusic({ play, inScene: () => state.running, loadYaml: async <T>() => TABLE as unknown as T });
    const loadMap = (map: string): void => { fm.reset(); fm.frame(map, 'walking', 'dungeon'); };   // ExplorationScene.playMapMusic
    return { fm, state, started, loadMap };
  };

  it('a cue started in a cutscene survives the map load of its warp, unbroken, and ends with the cutscene', async () => {
    const { fm, state, started, loadMap } = scene();
    await fm.init();
    fm.frame('cavern-earth-b5', 'walking', 'dungeon');
    state.running = true;
    fm.override('sad');
    loadMap('cavern-earth-b5');                      // the scene's warp: the last line is still to come
    loadMap('marsh-cave-b1');                        // and a warp to another map
    expect(started).toEqual(['volcano', 'sad']);     // still the cue, not restarted
    state.running = false;
    fm.frame('marsh-cave-b1', 'walking', 'dungeon');
    fm.frame('marsh-cave-b1', 'walking', 'dungeon');
    expect(started).toEqual(['volcano', 'sad', 'dungeon']);
  });

  it('a held cue starts again after a battle inside the cutscene; a second cue replaces the first', async () => {
    const { fm, state, started, loadMap } = scene();
    await fm.init();
    state.running = true;
    fm.override('tension');
    state.current = 'victory';                       // a battle played its own tracks
    loadMap('elf-castle');                           // onResume: playMapMusic
    fm.override('crystal');
    loadMap('elf-castle');
    expect(started).toEqual(['tension', 'tension', 'crystal']);
  });

  it('a cutscene with no cue holds nothing: its warp plays the new map\'s track', async () => {
    const { fm, state, started, loadMap } = scene();
    await fm.init();
    fm.frame('cornelia', 'walking', 'town');
    state.running = true;
    loadMap('gurgu-b1');
    expect(started).toEqual(['town', 'volcano']);
  });

  it('without a loader (a test mock), each map plays its own track', async () => {
    const play = vi.fn().mockResolvedValue(undefined);
    const fm = new FieldMusic({ play });
    await fm.init();
    fm.frame('gurgu-b1', 'walking', 'dungeon');
    expect(play).toHaveBeenLastCalledWith('dungeon');
  });
});
