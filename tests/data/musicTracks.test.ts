/**
 * The SNES-route music tracks (docs/MUSIC_PLAN.md 5.6, 7): every song that sets `max_voices` passes the score check
 * of `assets-src/audio/check_tracks.py` (eight notes at most at once, a loop of 60 s or more, no stray melody note),
 * and the demo tracks are built beside the live ones but named in no manifest, so the game never loads them. The
 * decoded checks (seam, clipping, band, byte-stable builds) need ffmpeg and a render: `check_tracks.py --built --twice`.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';

interface Row { ok: boolean; problems: string[]; voices: number; seconds: number; loop: boolean; loop_start: number; bpm: number; key: string }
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

  it('tranche 4 (towns and castle): the five tracks are SNES-route songs at their rows\' tempo and key, in the manifest', () => {
    const rows: Array<[string, number, string]> = [
      ['town', 104, 'F major'], ['town_elf', 88, 'E major'], ['town_blight', 72, 'D minor'],
      ['town_far', 144, 'Bb major'], ['castle', 84, 'Bb major'],        // town_far: 6/8, a dotted quarter = 96
    ];
    for (const [id, bpm, key] of rows) {
      expect(report[id], id).toBeDefined();
      expect(report[id].bpm, id).toBe(bpm);
      expect(report[id].key, id).toContain(key);
      expect(Object.keys(manifest.music), id).toContain(id);
      expect(existsSync(`assets/audio/music/${id}.ogg`), id).toBe(true);
    }
    const legacy = readFileSync('assets-src/audio/songs_legacy_towns.py', 'utf-8');
    expect(legacy).toContain('def town()');
    expect(legacy).toContain('def castle()');
    expect(readFileSync('assets-src/audio/__init__.py', 'utf-8')).not.toMatch(/import[^)]*songs_legacy/);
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
