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

describe('Music tranche 5, travel (MUSIC_PLAN 4, 8, 10): overworld, ship, airship, keyitem', () => {
  const report = scoreCheck();
  const TRANCHE = ['overworld', 'ship', 'airship', 'keyitem'];
  const src = (file: string) => readFileSync(`assets-src/audio/${file}`, 'utf-8');
  const loopStart = (id: string) => { const e = manifest.music[id]; return typeof e === 'string' ? 0 : e.loopStart; };

  it.each(TRANCHE)('%s is on the SNES route (it sets max_voices), in the manifest and built', (id) => {
    expect(Object.keys(report), id).toContain(id);
    expect(report[id].problems).toEqual([]);
    expect(Object.keys(manifest.music)).toContain(id);
    expect(existsSync(pathOf(manifest.music[id]))).toBe(true);
  });

  it('the rows of the plan: tempo by length, the loops of 86, 71 and 63 s, the introductions of 2 and 4 bars', () => {
    expect(report.overworld.loop_start).toBeCloseTo((2 * 4 * 60) / 112, 4);
    expect(report.overworld.seconds - report.overworld.loop_start).toBeCloseTo((40 * 4 * 60) / 112, 1);   // 85.7 s
    expect(report.ship.loop_start).toBe(0);
    expect(report.ship.seconds).toBeCloseTo((64 * 2 * 60) / 108, 1);          // 6/8: two dotted beats a bar, 71.1 s
    expect(report.airship.loop_start).toBeCloseTo((4 * 4 * 60) / 152, 4);
    expect(report.airship.seconds - report.airship.loop_start).toBeCloseTo((40 * 4 * 60) / 152, 1);       // 63.2 s
    for (const id of ['overworld', 'airship']) expect(loopStart(id), id).toBe(report[id].loop_start);
    expect(loopStart('ship')).toBe(0);
  });

  it('keyitem is a one-shot of about 3 s, and the field waits for it that long and a breath', () => {
    expect(report.keyitem.loop).toBe(false);
    expect(report.keyitem.seconds).toBeGreaterThan(2.7);
    expect(report.keyitem.seconds).toBeLessThan(3.3);
    const watch = readFileSync('src/scenes/exploration/keyItemWatch.ts', 'utf-8');
    const ms = Number(/KEY_ITEM_JINGLE_MS = (\d+);/.exec(watch)?.[1]);
    expect(ms).toBeGreaterThanOrEqual(report.keyitem.seconds * 1000);
    expect(ms - report.keyitem.seconds * 1000).toBeLessThan(400);
    expect(watch).toContain("KEY_ITEM_JINGLE = 'keyitem'");
  });

  it('the old songs are kept in songs_legacy_travel.py and are not registered', () => {
    const legacy = src('songs_legacy_travel.py');
    for (const id of ['overworld', 'ship', 'airship']) expect(legacy, id).toContain(`def ${id}() -> Song:`);
    expect(legacy).not.toMatch(/^ALL = /m);
    for (const use of ['songs_legacy_travel.LEGACY', 'songs_legacy_travel,', 'songs_legacy_travel)']) expect(src('__init__.py')).not.toContain(use);
    expect(src('songs_field.py')).not.toContain('def overworld');
  });

  it('the songs quote the plan: the main theme of songs_front.py, the party motif in sequence and as the ostinato', () => {
    const travel = src('songs_travel.py');
    expect(travel).toContain('from .songs_front import THEME_1, THEME_2');
    expect(travel).toContain('(P(THEME_1) + P(THEME_2)).transpose(-3)');                    // the airship: the theme on E
    expect(travel).toContain('"A5:8 B5:8 E6:4 C6:2  F5:8 G5:8 C6:4 A5:2  G5:8 A5:8 D6:4 B5:2  C6:8 D6:8 G6:4 E6:2"');   // 1 2 5 3 on Am, F, G, C
    expect(travel).toContain('PHRASE = "F#5:4 E5:8 D5:4 A5:8  D6:2 C#6:8 B5:8  A5:4 G5:8 F#5:4 E5:8  "');             // the theme's bars 5 to 8 in 6/8
    expect(src('songs_jingles.py')).toContain('lead=P("C5:8 D5:8 G5:4 E5:2")');             // the party motif itself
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

describe('Music tranche 2, the great foes (MUSIC_PLAN 4, 8, 11): fiend, chaos, chaos_final', () => {
  const report = scoreCheck();
  const TRANCHE = ['fiend', 'chaos', 'chaos_final'];
  const loopStart = (id: string) => { const e = manifest.music[id]; return typeof e === 'string' ? 0 : e.loopStart; };

  it.each(TRANCHE)('%s is on the SNES route (it sets max_voices), in the manifest and built', (id) => {
    expect(Object.keys(report), id).toContain(id);
    expect(report[id].problems).toEqual([]);
    expect(Object.keys(manifest.music)).toContain(id);
    expect(existsSync(pathOf(manifest.music[id]))).toBe(true);
  });

  it('the rows of the plan: tempo, key, the introductions of 4, 8 and 8 bars, the loops of 64, 91 and 123 s', () => {
    expect(report.fiend.bpm).toBe(225);                                       // 12/8: a dotted quarter = 150
    expect(report.fiend.key).toContain('D minor');
    expect(report.fiend.loop_start).toBeCloseTo((4 * 6 * 60) / 225, 4);
    expect(report.fiend.seconds - report.fiend.loop_start).toBeCloseTo((40 * 6 * 60) / 225, 1);            // 64.0 s
    expect(report.chaos.bpm).toBe(132);
    expect(report.chaos.key).toContain('G minor');
    expect(report.chaos.loop_start).toBeCloseTo((8 * 4 * 60) / 132, 4);
    expect(report.chaos.seconds - report.chaos.loop_start).toBeCloseTo((50 * 4 * 60) / 132, 1);            // 90.9 s
    expect(report.chaos_final.bpm).toBe(172);
    expect(report.chaos_final.key).toContain('E minor to E major');
    expect(report.chaos_final.loop_start).toBeCloseTo((8 * 4 * 60) / 172, 4);
    expect(report.chaos_final.seconds - report.chaos_final.loop_start).toBeCloseTo((88 * 4 * 60) / 172, 1); // 122.8 s
    for (const id of TRANCHE) expect(loopStart(id), id).toBe(report[id].loop_start);
  });

  it('boss is untouched by this tranche: still the plain manifest path of the live track', () => {
    expect(manifest.music.boss).toBe('assets/audio/music/boss.ogg');
  });
});
