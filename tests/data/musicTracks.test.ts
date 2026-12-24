/**
 * The SNES-route music tracks (docs/MUSIC_PLAN.md 5.6, 7): every song that sets `max_voices` passes the score check
 * of `assets-src/audio/check_tracks.py` (eight notes at most at once, a loop of 60 s or more, no stray melody note),
 * and the demo tracks are built beside the live ones but named in no manifest, so the game never loads them. The
 * decoded checks (seam, clipping, band, byte-stable builds) need ffmpeg and a render: `check_tracks.py --built --twice`.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';

interface Row { ok: boolean; problems: string[]; voices: number; seconds: number; loop: boolean; loop_start: number }
interface VoiceRow { ok: boolean; problems: string[]; worst_cents?: number; lanes?: number }

const DEMOS = ['demo_battle', 'demo_town', 'demo_title'];
const manifest = JSON.parse(readFileSync('assets/data/audio-manifest.json', 'utf-8')) as { music: Record<string, string | { path: string; loopStart?: number }> };
const pathOf = (entry: string | { path: string }) => (typeof entry === 'string' ? entry : entry.path);

function report<T>(script: string): Record<string, T> {
  try {
    return JSON.parse(execFileSync('python3', ['-I', `assets-src/audio/${script}`], { encoding: 'utf-8', timeout: 120_000 })) as Record<string, T>;
  } catch (e) {
    const out = (e as { stdout?: string }).stdout;
    if (!out) throw e;
    return JSON.parse(out) as Record<string, T>;   // exit 1: the report still names the problems
  }
}
const scoreCheck = () => report<Row>('check_tracks.py');

describe('SNES-route music tracks (MUSIC_PLAN 5.6)', () => {
  const report = scoreCheck();

  it('checks the three demo tracks', () => {
    for (const id of DEMOS) expect(Object.keys(report), id).toContain(id);
  });

  it.each(Object.entries(report))('%s: eight voices at most, a full loop, no stray note', (_id, row) => {
    expect(row.problems).toEqual([]);
    expect(row.voices).toBeLessThanOrEqual(8);
    if (row.loop) expect(row.seconds).toBeGreaterThanOrEqual(60);
  });

  it.each(DEMOS)('%s is built and in no manifest', (id) => {
    expect(existsSync(`assets/audio/music/${id}.ogg`)).toBe(true);
    expect(Object.keys(manifest.music)).not.toContain(id);
    expect(Object.values(manifest.music).map(pathOf).join(' ')).not.toContain(id);
  });

  it('a loop is 60 s or more without its introduction, and demo_battle has one of four bars', () => {
    for (const [id, row] of Object.entries(report)) if (row.loop) expect(row.seconds - row.loop_start, id).toBeGreaterThanOrEqual(60);
    expect(report.demo_battle.loop_start).toBeCloseTo((4 * 4 * 60) / 164, 4);
    expect(report.demo_town.loop_start).toBe(0);
  });

  it('a loop start in the manifest is the one its song gives, and no test phrase is in the manifest or built into assets/', () => {
    for (const [id, entry] of Object.entries(manifest.music)) {
      if (typeof entry !== 'string' && entry.loopStart !== undefined) expect(entry.loopStart, id).toBe(report[id]?.loop_start);
    }
    for (const id of Object.keys(report).filter((k) => k.startsWith('phrase_'))) {
      expect(Object.keys(manifest.music)).not.toContain(id);
      expect(existsSync(`assets/audio/music/${id}.ogg`), id).toBe(false);
    }
  });
});

describe('Music tranche 3, front of house (MUSIC_PLAN 4, 8): title, opening, menu, shop, inn', () => {
  const report = scoreCheck();
  const TRANCHE = ['title', 'opening', 'menu', 'shop', 'inn'];
  const src = (file: string) => readFileSync(`assets-src/audio/${file}`, 'utf-8');

  it.each(TRANCHE)('%s is on the SNES route (it sets max_voices), in the manifest and built', (id) => {
    expect(Object.keys(report), id).toContain(id);
    expect(report[id].problems).toEqual([]);
    expect(Object.keys(manifest.music)).toContain(id);
    expect(existsSync(pathOf(manifest.music[id]))).toBe(true);
  });

  it('the rows of the plan: tempo by length, the opening loops from the end of its four bars, the inn is a one-shot of about 7 s', () => {
    expect(report.title.seconds).toBeCloseTo((24 * 4 * 60) / 76, 1);
    expect(report.opening.loop_start).toBeCloseTo((4 * 4 * 60) / 92, 4);
    expect(report.opening.seconds - report.opening.loop_start).toBeCloseTo((28 * 4 * 60) / 92, 1);
    expect(report.menu.seconds).toBeCloseTo((20 * 4 * 60) / 80, 1);
    expect(report.shop.seconds).toBeCloseTo((32 * 4 * 60) / 126, 1);
    expect(report.inn.loop).toBe(false);
    expect(report.inn.seconds).toBeGreaterThan(6);
    expect(report.inn.seconds).toBeLessThan(8);
    const opening = manifest.music.opening;
    expect(typeof opening === 'string' ? 0 : opening.loopStart).toBe(report.opening.loop_start);
  });

  it('the old songs are kept in songs_legacy_front.py and are not registered', () => {
    const legacy = src('songs_legacy_front.py');
    for (const id of ['title', 'shop', 'opening', 'menu']) expect(legacy, id).toContain(`def ${id}() -> Song:`);
    expect(legacy).not.toMatch(/^ALL = /m);
    for (const use of ['songs_legacy_front.LEGACY', 'songs_legacy_front,', 'songs_legacy_front)']) expect(src('__init__.py')).not.toContain(use);
  });

  it('the menu and the title play the crystal figure of the plan (root, fifth, ninth, third), never a closed 1-2-3-5 run', () => {
    expect(src('songs_front.py')).toContain('Held(Fig(CRYSTAL, step=0.5');
    expect(src('songs_demo.py')).toContain('CRYSTAL = [(0, "r"), (0, "5"), (1, "2"), (1, "3"), (1, "5"), (2, "2"), (2, "3"), (2, "5"),');
  });
});

describe('SNES-route voices (MUSIC_PLAN 5.1; assets-src/audio/check_voices.py)', () => {
  const voices = report<VoiceRow>('check_voices.py');
  const NEW = ['s_tremolo', 's_pipeorgan', 's_clarinet', 's_glock'];

  it('registers the voices of the engine tranche and the sampled kit with its hand percussion', () => {
    for (const id of NEW) expect(Object.keys(voices), id).toContain(id);
    expect(voices.kit.lanes).toBe(11);            // k s h H 1 2 3 T C of the old kit, t tambourine, r rim
  });

  it.each(Object.entries(voices))('%s is in tune across its zones (6 cents) / builds the same twice', (_id, row) => {
    expect(row.problems).toEqual([]);
  });

  it('every new voice and the kit are used by a test phrase', () => {
    const src = readFileSync('assets-src/audio/songs_phrases.py', 'utf-8');
    for (const id of NEW) expect(src, id).toContain(`"${id}"`);
    expect(src).toContain('_kit_phrase("phrase_kit", "kit", True)');
  });
});
