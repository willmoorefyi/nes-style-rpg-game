/**
 * Music tranche 9, the story cues (docs/MUSIC_PLAN.md 4, 8, 14): `sad`, `tension` and `crystal` are SNES-route songs
 * at their rows' tempo, metre and key, built and in the manifest; every `music` step of a cutscene names a track of
 * the manifest; and the cues play where the plan's table says: a death, a threat before a fight, a crystal's
 * restoration, and the one sacred map; the opening's cue and the bosses' `preBattleMusic` (tension under the words
 * before the fight) are in the same table. The decoded checks need ffmpeg: `check_tracks.py sad tension crystal --built
 * --twice`.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { parse } from 'yaml';
import { FieldMusic, trackFor, type MusicTable } from '../../src/scenes/exploration/fieldMusic.js';
import { CutsceneManager, type CutsceneStep } from '../../src/systems/CutsceneManager.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { Inventory } from '../../src/entities/Inventory.js';

interface Row { ok: boolean; problems: string[]; voices: number; seconds: number; loop: boolean; loop_start: number; bpm: number; key: string }
interface Step { type: string; track?: string; text?: string; flag?: string; item?: string }
interface Script { id: string; steps: Step[] }

const CUES = ['sad', 'tension', 'crystal'];
const manifest = JSON.parse(readFileSync('assets/data/audio-manifest.json', 'utf-8')) as { music: Record<string, string | { path: string }> };
const scripts = parse(readFileSync('assets/data/cutscenes.yaml', 'utf-8')) as Script[];
const script = (id: string): Step[] => scripts.find((s) => s.id === id)?.steps ?? [];
const src = readFileSync('assets-src/audio/songs_cues.py', 'utf-8');
const report = JSON.parse(execFileSync('python3', ['-I', 'assets-src/audio/check_tracks.py', ...CUES], { encoding: 'utf-8', timeout: 120_000 })) as Record<string, Row>;

describe('Music tranche 9: the three cue tracks (MUSIC_PLAN 4)', () => {
  it.each(CUES)('%s is on the SNES route, loops whole, is in the manifest and built', (id) => {
    expect(report[id].problems).toEqual([]);
    expect(report[id].voices).toBeLessThanOrEqual(8);
    expect(report[id].loop).toBe(true);
    expect(report[id].loop_start).toBe(0);
    expect(report[id].seconds).toBeGreaterThanOrEqual(60);
    expect(manifest.music[id]).toBe(`assets/audio/music/${id}.ogg`);
    expect(existsSync(`assets/audio/music/${id}.ogg`)).toBe(true);
  });

  it('the rows of the plan: 66 in 3/4 in A minor (24 bars), 100 on a C# pedal (26 bars), 60 in C Lydian (16 bars)', () => {
    expect(report.sad.bpm).toBe(66);
    expect(report.sad.key).toContain('A minor');
    expect(report.sad.seconds).toBeCloseTo((24 * 3 * 60) / 66, 1);          // 65.5 s
    expect(report.tension.bpm).toBe(100);
    expect(report.tension.key).toContain('C# pedal');
    expect(report.tension.seconds).toBeCloseTo((26 * 4 * 60) / 100, 1);     // 62.4 s
    expect(report.crystal.bpm).toBe(60);
    expect(report.crystal.key).toContain('C Lydian');
    expect(report.crystal.seconds).toBeCloseTo((16 * 4 * 60) / 60, 1);      // 64.0 s
  });

  it('the songs quote the plan: the loss motif in 3/4, the fiend motif\'s head by semitones, the crystal figure and the theme\'s cell augmented', () => {
    expect(src).toContain('A = P("r:4 C5:4 B4:4  E5:2.  r:4 D5:4 C5:4  A4:2.');              // b3 2, up to 5 | 4 b3, down to 1
    expect(src).toContain('Ev(0.0, 1.5, at(0), 0.85, True), Ev(1.5, 0.5, at(6), 0.8, True), Ev(2.0, 2.0, at(5), 0.85, True)');   // 1, the tritone, 4
    expect(src).toMatch(/cell\(0, OPEN[^\n]*\n\s*cell\(1, OPEN[^\n]*\n\s*cell\(2, OPEN[^\n]*\n\s*cell\(3, DIM[^\n]*\n\s*cell\(4, DIM[^\n]*\n\s*cell\(5, DIM/);
    expect(src).toContain('harp = Fig(CRYSTAL, step=0.25');                                  // never the closed 1-2-3-5 run
    expect(src).toContain('CELL = "E6:2. D6:4  C6:2 G6:2"');                                 // 3 2 1, up to 5, at twice the length
    for (const voice of ['"s_piano"', '"s_oboe"', '"s_strings"', '"s_tremolo"', '"s_timpani"', '"s_choir"', '"s_harp"', '"s_musicbox"']) expect(src, voice).toContain(voice);
    expect(src).not.toContain('"kit"');
  });
});

describe('Music tranche 9: where the cues play (MUSIC_PLAN 14)', () => {
  it('every music step of a cutscene names a track of the manifest', () => {
    for (const s of scripts) for (const step of s.steps) if (step.type === 'music') expect(step.track! in manifest.music, `${s.id}: ${step.track}`).toBe(true);
  });

  // cutscene, the tracks of its music steps in order, and the words of the dialog line each one stands before
  const TABLE: Array<[string, Array<[string, RegExp | null]>]> = [
    ['opening', [['sad', /veiled in darkness/]]],                         // played by OpeningSequence, not the field
    ['elf_o_crown_taken', [['tension', null]]],                          // before the crown is taken: the scene's first step
    ['ert_lich_falls', [['sad', /crown cracks/]]],
    ['ert_earth_crystal', [['crystal', /bound the earth's life/]]],
    ['fir_ashen_falls', [['crystal', /thread of flame/]]],
    ['wat_drowned_falls', [['sad', /king folds down/], ['crystal', /dark crystal takes the light/]]],
    ['wnd_seraph_falls', [['crystal', /cloudy crystal/]]],
    ['pst_time_gate', [['crystal', /Four small lights/]]],
    ['a1_bridge_finished', [['opening', /Foreman/]]],
  ];

  it.each(TABLE)('%s plays its cues at their lines', (id, cues) => {
    const steps = script(id);
    const at = steps.flatMap((s, i) => (s.type === 'music' ? [i] : []));
    expect(at.map((i) => steps[i].track)).toEqual(cues.map(([track]) => track));
    cues.forEach(([, line], n) => {
      const next = steps[at[n] + 1];
      if (line) expect(next.text ?? '', id).toMatch(line);
      else expect(at[n], id).toBe(0);
    });
  });

  // The scene played through the real step runner and the field's resolver. The host keeps a track that is already
  // playing (as AudioManager.playMusic does) and a `warp` loads its map as ExplorationScene does (reset, then frame).
  it.each(TABLE)('%s: every line after a cue is heard under it, over the scene\'s warp too, and no cue starts twice', async (id, cues) => {
    const table = parse(readFileSync('assets/data/music-map.yaml', 'utf-8')) as MusicTable;
    const state = { running: true, current: 'dungeon' };
    const started: string[] = [];
    const heard: Array<[string, string]> = [];
    const fm = new FieldMusic({
      play: (t) => { if (t !== state.current) { state.current = t; started.push(t); } },
      inScene: () => state.running, loadYaml: async <T>() => table as unknown as T,
    });
    await fm.init();
    let warps = 0;
    const bag = new Inventory();
    bag.add('crown');                                 // elf_o_crown_taken takes it
    await new CutsceneManager({
      showDialog: async (text) => { heard.push([state.current, text]); },
      flags: new GameFlags(), party: [], inventory: bag,
      music: (t) => fm.override(t),
      backdrop: async () => undefined,                // the opening's (its host is OpeningSequence, which shows them)
      warp: async (w) => { warps++; fm.reset(); fm.frame(w.map, 'walking', 'dungeon'); },
    }).play(script(id) as CutsceneStep[]);
    expect(started, id).toEqual(cues.map(([track]) => track));
    let want: string | null = null;
    let n = 0;
    for (const [track, text] of heard) {
      if (n < cues.length && (cues[n][1] === null || cues[n][1]!.test(text))) want = cues[n++][0];
      if (want) expect(track, `${id}: "${text}"`).toBe(want);
    }
    expect(n, id).toBe(cues.length);
    if (id === 'elf_o_crown_taken' || id === 'ert_lich_falls') expect(warps, id).toBe(1);
    // the scene over, the first free frame brings the field's track back
    state.running = false;
    fm.frame('cavern-earth-b5', 'walking', 'dungeon');
    expect(state.current, id).toBe('volcano');
  });

  it('no other cutscene has a music step, and each cue is played by at least one', () => {
    const withMusic = scripts.filter((s) => s.steps.some((x) => x.type === 'music')).map((s) => s.id).sort();
    expect(withMusic).toEqual(TABLE.map(([id]) => id).sort());
    const played = new Set(scripts.flatMap((s) => s.steps.filter((x) => x.type === 'music').map((x) => x.track)));
    for (const id of CUES) expect(played, id).toContain(id);
  });

  // A boss's words before its fight: the scripted encounter's `preBattleMusic` (its NPC's dialog, then its message).
  interface Enc { enemyIds: string[]; npc?: string; message?: string; preBattleMusic?: string }
  interface CompiledMap { id: string; npcs?: Array<{ id: string }>; scriptedEncounters?: Enc[] }
  const mapFiles = ['assets/maps', 'assets/maps/ai'].flatMap((d) => readdirSync(d).filter((f) => f.endsWith('.yaml') && f !== 'index.yaml').map((f) => `${d}/${f}`));
  // only the maps whose text names the field are parsed (the compiled maps are 230 MB)
  const cued = mapFiles.flatMap((f) => {
    const text = readFileSync(f, 'utf-8');
    if (!text.includes('preBattleMusic')) return [];
    const m = parse(text) as CompiledMap;
    return (m.scriptedEncounters ?? []).filter((e) => e.preBattleMusic !== undefined).map((e) => ({ file: f, map: m, enc: e }));
  });
  // the map and the boss whose pre-fight lines play `tension`: Garland, the four fiends, Chaos
  const BOSS_CUES: Array<[string, string]> = [
    ['temple-of-fiends', 'garland'], ['cavern-earth-b5', 'lich'], ['gurgu-b5', 'ashen_queen'],
    ['sea-shrine-b5', 'drowned_sovereign'], ['sky-castle-5f', 'hollow_seraph'], ['past-chaos', 'chaos'],
  ];

  it('every preBattleMusic of a map names a track of the manifest and stands on an encounter with lines to play under', () => {
    expect(cued.length).toBeGreaterThan(0);
    for (const { file, enc } of cued) {
      expect(enc.preBattleMusic! in manifest.music, `${file}: ${enc.preBattleMusic}`).toBe(true);
      expect(enc.message, file).toBeTruthy();
    }
  });

  it('Garland, the four fiends and Chaos speak under tension, and no other fight has a cue', () => {
    const maps = [...new Set(cued.filter(({ file }) => file.includes('/ai/')).map(({ map }) => map.id))].sort();
    expect(maps).toEqual(BOSS_CUES.map(([id]) => id).sort());
    for (const [id, boss] of BOSS_CUES) {
      const m = parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as CompiledMap;
      const fights = (m.scriptedEncounters ?? []).filter((e) => e.enemyIds[0] === boss);
      expect(fights.length, id).toBeGreaterThan(0);
      for (const e of fights) expect(e.preBattleMusic, id).toBe('tension');
      // the fight a talk starts names an NPC of the map: its dialog is the first of the lines under the cue
      const talked = fights.filter((e) => e.npc);
      expect(talked.length, id).toBe(1);
      expect((m.npcs ?? []).map((n) => n.id), id).toContain(talked[0].npc);
    }
  });

  it('a crystal cue comes before the step that lights the crystal or opens the gate', () => {
    const lit: Array<[string, string]> = [
      ['ert_earth_crystal', 'EARTH_CRYSTAL_LIT'], ['fir_ashen_falls', 'FIRE_CRYSTAL_LIT'], ['wat_drowned_falls', 'WATER_CRYSTAL_LIT'],
      ['wnd_seraph_falls', 'WIND_CRYSTAL_LIT'], ['pst_time_gate', 'TIME_GATE_OPEN'],
    ];
    for (const [id, flag] of lit) {
      const steps = script(id);
      const cue = steps.findIndex((s) => s.type === 'music' && s.track === 'crystal');
      // the water crystal's flag is set a line before its light is told: the cue stands at the telling
      if (id !== 'wat_drowned_falls') expect(cue, id).toBeLessThan(steps.findIndex((s) => s.flag === flag));
      expect(cue, id).toBeGreaterThanOrEqual(0);
    }
  });

  it('the wayside shrine plays crystal; the rest of Cornelia keeps town', () => {
    const table = parse(readFileSync('assets/data/music-map.yaml', 'utf-8')) as MusicTable;
    expect(trackFor(table, 'cornelia-house-shrine', 'walking', 'town')).toBe('crystal');
    expect(trackFor(table, 'cornelia', 'walking', 'town')).toBe('town');
    expect(table.maps.filter((r) => r.track === 'crystal').map((r) => r.glob)).toEqual(['cornelia-house-shrine']);
  });
});
