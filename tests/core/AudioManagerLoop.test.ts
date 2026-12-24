/**
 * The loop start of a music track (pass MU, docs/MUSIC_PLAN.md 5.4): a manifest entry `{ path, loopStart }` makes
 * the looping source return to `loopStart` instead of to 0, so a track's introduction is heard once. A plain path
 * loops whole, as before. The demo track that proves it is in no manifest: the build writes its loop start to
 * `assets/audio/music/loop-starts.json`, and this test plays it through an entry made from that file.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { AudioManager, type AudioManifest } from '../../src/core/AudioManager.js';

interface FakeSource { buffer: unknown; loop: boolean; loopStart: number; loopEnd: number; started: number[]; }

const DURATION = 70.25;                // demo_battle: 48 bars at 164 bpm
let sources: FakeSource[];

beforeEach(() => {
  sources = [];
  vi.stubGlobal('AudioContext', class {
    state = 'running';
    currentTime = 0;
    destination = {};
    decodeAudioData = async () => ({ duration: DURATION });
    createGain = () => ({ gain: { value: 1, linearRampToValueAtTime: vi.fn() }, connect: vi.fn() });
    createBufferSource = () => {
      const s = { buffer: null, loop: false, loopStart: 0, loopEnd: 0, started: [] as number[],
        connect: vi.fn(), stop: vi.fn(), start(when = 0) { s.started.push(when); } };
      sources.push(s);
      return s;
    };
  });
  vi.stubGlobal('fetch', vi.fn(async () => ({ ok: true, arrayBuffer: async () => new ArrayBuffer(8) })));
});

afterEach(() => { vi.unstubAllGlobals(); });

async function play(manifest: AudioManifest, id: string, loop = true): Promise<FakeSource> {
  const audio = new AudioManager();
  await audio.init(manifest);
  await audio.playMusic(id, loop);
  expect(audio.currentTrack).toBe(id);
  return sources[sources.length - 1];
}

describe('AudioManager loop start (MUSIC_PLAN 5.4)', () => {
  it('a plain path loops the whole file: no loop points are set', async () => {
    const s = await play({ music: { town: 'assets/audio/music/town.ogg' }, sfx: {} }, 'town');
    expect(s.loop).toBe(true);
    expect([s.loopStart, s.loopEnd]).toEqual([0, 0]);
    expect(fetch).toHaveBeenCalledWith('assets/audio/music/town.ogg');
  });

  it('an entry with loopStart starts at 0 and loops from loopStart to the end of the buffer', async () => {
    const s = await play({ music: { boss: { path: 'assets/audio/music/boss.ogg', loopStart: 6.5 } }, sfx: {} }, 'boss');
    expect(fetch).toHaveBeenCalledWith('assets/audio/music/boss.ogg');
    expect(s.loop).toBe(true);
    expect(s.loopStart).toBe(6.5);
    expect(s.loopEnd).toBe(DURATION);
    expect(s.started).toEqual([0]);            // the introduction is played, once
  });

  it('an entry without loopStart, or with one outside the file, loops whole', async () => {
    const manifest: AudioManifest = { music: { a: { path: 'a.ogg' }, b: { path: 'b.ogg', loopStart: DURATION + 1 } }, sfx: {} };
    for (const id of ['a', 'b']) {
      const s = await play(manifest, id);
      expect([s.loop, s.loopStart, s.loopEnd], id).toEqual([true, 0, 0]);
    }
  });

  it('a one-shot (loop = false) ignores the loop start', async () => {
    const s = await play({ music: { v: { path: 'v.ogg', loopStart: 2 } }, sfx: {} }, 'v', false);
    expect([s.loop, s.loopStart, s.loopEnd]).toEqual([false, 0, 0]);
  });

  it('demo_battle loops from the end of its four-bar introduction (the build\'s side file)', async () => {
    const starts = JSON.parse(readFileSync('assets/audio/music/loop-starts.json', 'utf-8')) as Record<string, number>;
    expect(starts.demo_battle).toBeCloseTo((4 * 4 * 60) / 164, 4);          // four bars of 4/4 at 164 bpm: 5.8537 s
    const path = 'assets/audio/music/demo_battle.ogg';
    const s = await play({ music: { demo_battle: { path, loopStart: starts.demo_battle } }, sfx: {} }, 'demo_battle');
    expect(s.loopStart).toBe(starts.demo_battle);
    expect(s.loopEnd).toBe(DURATION);
  });
});
