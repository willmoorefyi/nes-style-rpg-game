/**
 * The SNES-route music tracks (docs/MUSIC_PLAN.md 5.6, 7): every song that sets `max_voices` passes the score check
 * of `assets-src/audio/check_tracks.py` (eight notes at most at once, a loop of 60 s or more, no stray melody note),
 * and the demo tracks are built beside the live ones but named in no manifest, so the game never loads them. The
 * decoded checks (seam, clipping, band, byte-stable builds) need ffmpeg and a render: `check_tracks.py --built --twice`.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync } from 'node:fs';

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

describe('Music tranche 1, the battle set (MUSIC_PLAN 4, 8, 11): battle, battle_remix, boss, victory, gameover', () => {
  const report = scoreCheck();
  const TRANCHE = ['battle', 'battle_remix', 'boss', 'victory', 'gameover'];
  const src = (file: string) => readFileSync(`assets-src/audio/${file}`, 'utf-8');
  const loopStart = (id: string) => { const e = manifest.music[id]; return typeof e === 'string' ? 0 : e.loopStart; };

  it.each(TRANCHE)('%s is on the SNES route (it sets max_voices), in the manifest and built', (id) => {
    expect(Object.keys(report), id).toContain(id);
    expect(report[id].problems).toEqual([]);
    expect(Object.keys(manifest.music)).toContain(id);
    expect(existsSync(pathOf(manifest.music[id]))).toBe(true);
  });

  it('the rows of the plan: tempo and key, the loops of 64, 65 and 63 s after introductions of 4, 2 and 4 bars', () => {
    const rows: Array<[string, number, string, number, number]> = [   // id, bpm, key, bars of introduction, bars of loop
      ['battle', 164, 'A minor', 4, 44], ['battle_remix', 176, 'E minor', 2, 48], ['boss', 152, 'C minor', 4, 40],
    ];
    for (const [id, bpm, key, intro, bars] of rows) {
      expect(report[id].bpm, id).toBe(bpm);
      expect(report[id].key, id).toContain(key);
      expect(report[id].loop_start, id).toBeCloseTo((intro * 4 * 60) / bpm, 4);
      expect(report[id].seconds - report[id].loop_start, id).toBeCloseTo((bars * 4 * 60) / bpm, 1);
      expect(loopStart(id), id).toBe(report[id].loop_start);
    }
  });

  it('victory and gameover are one-shots of about 9 and 14 s, in C major at 138 and A minor at 60', () => {
    expect(report.victory.loop).toBe(false);
    expect(report.victory.bpm).toBe(138);
    expect(report.victory.key).toContain('C major');
    expect(Math.abs(report.victory.seconds - 9)).toBeLessThan(0.5);
    expect(report.gameover.loop).toBe(false);
    expect(report.gameover.bpm).toBe(60);
    expect(report.gameover.key).toContain('A minor');
    expect(Math.abs(report.gameover.seconds - 14)).toBeLessThan(0.5);
  });

  it('the old songs are kept in songs_legacy_fight.py and are not registered', () => {
    const legacy = src('songs_legacy_fight.py');
    for (const id of ['battle', 'boss', 'victory', 'gameover']) expect(legacy, id).toContain(`def ${id}() -> Song:`);
    expect(legacy).not.toMatch(/^ALL = /m);
    for (const use of ['songs_legacy_fight.LEGACY', 'songs_legacy_fight,', 'songs_legacy_fight)']) expect(src('__init__.py')).not.toContain(use);
  });

  it('the songs quote the plan: the demo battle, the party motif (syncopated; twice in the fanfare), the fiend bass, the loss motif', () => {
    const fight = src('songs_fight.py');
    const outcome = src('songs_outcome.py');
    expect(fight).toContain('demo = demo_battle()');                                        // battle: the demo, note for note
    expect(fight).toContain('SYNC.format("E5", "F#5", "B5", "G5")');                         // 1 2 5 3 on E minor
    expect(fight).toContain('BAR = ((0, .45, 0), (.5, .2, 0), (.75, .2, 0), (1, .45, 0), (1.5, .45, 6),');   // 1, the tritone, then 4
    expect(outcome).toContain('MOTIF = P("C5:8 D5:8 G5:4 E5:2  F5:8 G5:8 C6:4 A5:2")');      // the party motif, twice
    expect(outcome).toContain('piano=P("C5:4 B4:4 E5:2")');                                  // the loss motif (3.5)
    expect(outcome).toContain('piano=P("D5:4 C5:4 A4:2")');
  });

  it('Remix battles play battle_remix unless the battle names a track (a boss)', () => {
    const scene = readFileSync('src/scenes/battle/remix/RemixBattleScene.ts', 'utf-8');
    expect(scene).toContain("playMusic(config.music ?? 'battle_remix')");
    expect(readFileSync('src/scenes/BattleScene.ts', 'utf-8')).toContain("playMusic(this.config.music ?? 'battle')");
  });
});

describe('Music tranche 7, heights and the end (MUSIC_PLAN 4, 8, 16): sky, past, ending', () => {
  const report = scoreCheck();
  const TRANCHE = ['sky', 'past', 'ending'];
  const src = (file: string) => readFileSync(`assets-src/audio/${file}`, 'utf-8');

  it.each(TRANCHE)('%s is on the SNES route (it sets max_voices), in the manifest, built, and loops whole', (id) => {
    expect(Object.keys(report), id).toContain(id);
    expect(report[id].problems).toEqual([]);
    expect(report[id].loop).toBe(true);
    expect(report[id].loop_start).toBe(0);
    expect(manifest.music[id]).toBe(`assets/audio/music/${id}.ogg`);
    expect(existsSync(pathOf(manifest.music[id]))).toBe(true);
  });

  it('the rows of the plan: sky 100 in A Lydian (28 bars, 67 s), past 88 in B minor (28 bars, 76 s)', () => {
    expect(report.sky.bpm).toBe(100);
    expect(report.sky.key).toContain('A Lydian');
    expect(report.sky.seconds).toBeCloseTo((28 * 4 * 60) / 100, 1);
    expect(report.past.bpm).toBe(88);
    expect(report.past.key).toContain('B minor');
    expect(report.past.seconds).toBeCloseTo((28 * 4 * 60) / 88, 1);
  });

  it('the ending is a medley of about 150 s whose sections keep their own tempo (Section.bpm): 80, 80, 88, 80, 92, 88, 88, 80', () => {
    const bars: Array<[number, number]> = [[8, 80], [8, 80], [8, 88], [4, 80], [8, 92], [4, 88], [4, 88], [8, 80]];
    const seconds = bars.reduce((sum, [n, bpm]) => sum + (n * 4 * 60) / bpm, 0);       // 148.5 s
    expect(report.ending.seconds).toBeCloseTo(seconds, 1);
    expect(Math.abs(report.ending.seconds - 150)).toBeLessThan(5);
    expect(report.ending.key).toContain('G major');
    const finale = src('songs_finale.py');
    expect([...finale.matchAll(/bpm=(\d+)\)/g)].map((m) => Number(m[1]))).toEqual(bars.map(([, bpm]) => bpm));
    expect(src('music.py')).toContain('bpm: float = 0.0                # this section\'s own tempo');
  });

  it('the old songs are kept in songs_legacy_heights.py and are not registered', () => {
    const legacy = src('songs_legacy_heights.py');
    for (const id of TRANCHE) expect(legacy, id).toContain(`def ${id}() -> Song:`);
    expect(legacy).not.toMatch(/^ALL = /m);
    for (const use of ['songs_legacy_heights.LEGACY', 'songs_legacy_heights,', 'songs_legacy_heights)', 'songs_story']) expect(src('__init__.py').split('"""')[2]).not.toContain(use);
    expect(existsSync('assets-src/audio/songs_story.py')).toBe(false);
  });

  it('the songs quote the plan: the crystal figure staccato, the theme in the minor over the fiend ground, the medley\'s motifs', () => {
    const heights = src('songs_heights.py');
    const finale = src('songs_finale.py');
    expect(heights).toContain('Track("box", "s_musicbox", pan=0.3, gain=0.62, gate=0.5');     // staccato: half gates
    expect(heights).toContain('box = Fig(CRYSTAL, step=0.25');
    expect(heights).toContain('FIEND_B = "B2:4. F3:8 E3:2  C3:4. D3:8 B2:2"');                 // 1, the tritone, 4 | b2 b3 1
    expect(heights).toContain('THEME_MINOR_1 = "D5:4. C#5:8 B4:4 F#5:4  G5:2. F#5:8 D5:8');    // 3 2 1, up to 5, in B minor
    expect(finale).toContain('LOSS = "G5:4 F#5:4 B5:2  A5:4 G5:4 E5:2"');                      // the loss motif in E minor
    expect(finale).toContain('LOSS_RESOLVED = "B5:4 A5:4 D6:2  C6:4 B5:4 G5:2"');              // the same in G major
    expect(finale).toContain('PARTY_SEQ = "C5:8 D5:8 G5:4 E5:2');
    expect(finale).toContain('from .songs_front import THEME_1, THEME_2');
    expect(finale).toContain('Fig(CRYSTAL, step=0.25');
    // the main theme is the last tune of the medley: the full statement is the section before the close
    expect(finale.indexOf('lead=P(THEME_2).transpose(-12)')).toBeGreaterThan(finale.indexOf('strings=S3'));
  });
});

describe('Music tranche 6, the depths (MUSIC_PLAN 4, 8, 15): dungeon, cave, volcano, temple', () => {
  const report = scoreCheck();
  const TRANCHE = ['dungeon', 'cave', 'volcano', 'temple'];
  const src = (file: string) => readFileSync(`assets-src/audio/${file}`, 'utf-8');

  it.each(TRANCHE)('%s is on the SNES route (it sets max_voices), in the manifest and built', (id) => {
    expect(Object.keys(report), id).toContain(id);
    expect(report[id].problems).toEqual([]);
    expect(Object.keys(manifest.music)).toContain(id);
    expect(existsSync(pathOf(manifest.music[id]))).toBe(true);
  });

  it('the rows of the plan: tempo and key, whole-file loops of 63, 63, 64 and 76 s', () => {
    const rows: Array<[string, number, string, number, number]> = [   // id, bpm as written, key, bars, beats a bar
      ['dungeon', 92, 'C minor', 24, 4], ['cave', 228, 'E minor', 80, 3],     // cave: 6/8, a dotted quarter = 76
      ['volcano', 120, 'D minor', 32, 4], ['temple', 76, 'D minor', 24, 4],
    ];
    for (const [id, bpm, key, bars, beats] of rows) {
      expect(report[id].bpm, id).toBe(bpm);
      expect(report[id].key, id).toContain(key);
      expect(report[id].loop_start, id).toBe(0);
      expect(report[id].seconds, id).toBeCloseTo((bars * beats * 60) / bpm, 1);
      expect(typeof manifest.music[id], id).toBe('string');             // no loop start: the whole file loops
    }
  });

  it('the old songs are kept in songs_legacy_depths.py and are not registered (the tranche-6 tidy moved the old cave, volcano and temple there)', () => {
    const legacy = src('songs_legacy_depths.py');
    for (const id of TRANCHE) expect(legacy, id).toContain(`def ${id}() -> Song:`);
    expect(legacy).not.toMatch(/^ALL = /m);
    expect(legacy).toContain('LEGACY = dict(dungeon=dungeon, cave=cave, volcano=volcano, temple=temple)');
    for (const gone of ['songs_caves', 'songs_halls']) {
      expect(existsSync(`assets-src/audio/${gone}.py`), gone).toBe(false);
      for (const file of readdirSync('assets-src/audio').filter((f) => f.endsWith('.py'))) expect(src(file), `${file} uses ${gone}`).not.toContain(gone);
    }
    for (const use of ['songs_legacy_depths.LEGACY', 'songs_legacy_depths,', 'songs_legacy_depths)']) expect(src('__init__.py')).not.toContain(use);
    expect(src('songs_field.py')).not.toContain('def dungeon');
  });

  it('the songs quote the plan: the fiend motif (first bar in the ostinato, its rhythm, in full at half speed), the crystal figure in the minor', () => {
    const depths = src('songs_depths.py');
    const lairs = src('songs_lairs.py');
    expect(depths).toContain('OSTINATO = P("C2:4. Gb2:8 F2:2  C2:4 G2:4 Ab2:4. G2:8")');          // 1, the tritone, 4; then no second bar of the motif
    expect(depths).toContain('CRYSTAL_68 = [(0, "r"), (0, "5"), (1, "2"), (1, "3"), (1, "5"), (2, "2"),');   // root, fifth, ninth, third: never 1-2-3-5
    expect(depths).toContain('scale = mode(4, DORIAN)');
    expect(lairs).toContain('FIEND_BAR = "{}:4. {}:8 {}:2"');                                      // a dotted quarter, an eighth, a half
    expect(lairs).toContain('UNMAKING = P("D3:2. Ab3!:4  G3:1  Eb3!:2. F3:4  D3:1")');             // 1 b5 4 | b2 b3 1 on D, twice as slow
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

describe('Music tranche 2, the great foes (MUSIC_PLAN 4, 8, 12): fiend, chaos, chaos_final', () => {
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

  it('boss stays its own track (tranche 1\'s), beside the three', () => {
    expect(pathOf(manifest.music.boss)).toBe('assets/audio/music/boss.ogg');
    expect(new Set(['boss', ...TRANCHE].map((id) => pathOf(manifest.music[id]))).size).toBe(4);
  });
});

describe('Music tranche 8, the Classic sites (MUSIC_PLAN 4, 8, 13): site_grave, site_wild, site_works', () => {
  const report = scoreCheck();
  const TRANCHE = ['site_grave', 'site_wild', 'site_works'];
  const src = readFileSync('assets-src/audio/songs_sites.py', 'utf-8');

  it.each(TRANCHE)('%s is on the SNES route (it sets max_voices), in the manifest as a whole-file loop, and built', (id) => {
    expect(Object.keys(report), id).toContain(id);
    expect(report[id].problems).toEqual([]);
    expect(manifest.music[id], id).toBe(`assets/audio/music/${id}.ogg`);
    expect(existsSync(`assets/audio/music/${id}.ogg`)).toBe(true);
  });

  it('the rows of the plan: tempo, metre, key, and loops of 63, 62 and 64 s', () => {
    expect(report.site_grave.bpm).toBe(80);
    expect(report.site_grave.key).toContain('G minor (3/4)');
    expect(report.site_grave.seconds).toBeCloseTo((28 * 3 * 60) / 80, 1);    // 63.0 s
    expect(report.site_wild.bpm).toBe(162);                                   // 6/8: a dotted quarter = 108
    expect(report.site_wild.key).toContain('E Dorian (6/8)');
    expect(report.site_wild.seconds).toBeCloseTo((56 * 3 * 60) / 162, 1);    // 62.2 s
    expect(report.site_works.bpm).toBe(120);
    expect(report.site_works.key).toContain('B minor');
    expect(report.site_works.seconds).toBeCloseTo((32 * 4 * 60) / 120, 1);   // 64.0 s
  });

  it('the motifs of the rows are in the score: the loss motif and the tritone, the party motif on E, the broken figure', () => {
    expect(src).toContain('Bb4:2 A4:4  D5:2.  C5:2 Bb4:4  G4:2.');           // loss motif in G minor, in 3/4
    expect(src).toContain('G4:2 Db5!:4  C5:2.');                             // the fiend motif's tritone, sinking
    expect(src).toContain('E5:8 F#5:8 B5:8 G5:4.');                          // party motif, 1 2 5 3 on E minor
    expect(src).toContain('A5:8 B5:8 E6:8 C#6:4.');                          // and on the Dorian major fourth
    expect(src).toMatch(/WHEEL = \[\(0, "r"\), \(0, "5"\), \(1, "2"\), None,/); // the crystal figure's order, with holes
  });
});
