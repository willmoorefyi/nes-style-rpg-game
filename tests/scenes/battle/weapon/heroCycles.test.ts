/**
 * Pass HW, D-HW48 (decision N5 of docs/HERO_NEW_CLASS_ART_PLAN.md): the walk and run cycles of a `@hw` sheet. A sheet
 * drawn with no run key plays its walk keys for the run at a shorter frame time (weapon-motion.yaml `cycles`); the
 * sheets with run keys (the classic 12) are unchanged. Synthetic sheet entries through the runtime's slicing, the
 * real sheets, the validator and the Python twin (hero_hw_review.py `sequences`).
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { aliasedRunFrames, hasRunKeys, heroCycle, runAlias } from '../../../../src/scenes/battle/weapon/heroCycles.js';
import { frameIndex, frameOf } from '../../../../src/scenes/battle/weapon/heroFrames.js';
import { animationOf } from '../../../../src/scenes/battle/weapon/weaponHands.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { sliceHeroSheet, type HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import type { PagedBattleMeta } from '../../../../src/rendering/battleAtlasPages.js';
import { blankPage, hwMeta, motion } from '../../../helpers/hwFixtures.js';
import { classicClasses, hwClasses } from '../../../helpers/hwClasses.js';

const m = motion();
const cycles = m.cycles!;
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const posesOf = (cls: string): string[] => (atlas.sheets[`${cls}@hw`] as HwSheetEntry).poses!;

/** A synthetic `<class>@hw` atlas entry with these extra frames, sliced as the runtime slices a sheet. */
function sheetWith(extra: string[]): string[] {
  const meta = hwMeta();
  const e = meta.sheets['warrior@hw'] as HwSheetEntry;
  e.poses = [...e.poses!, ...extra];
  e.fistRow = Math.ceil(e.poses.length / e.cols!);
  return sliceHeroSheet(meta, blankPage(24 * 80 * 2, 8 * 80 * 2), 'warrior@hw')!.poses;
}
const WALK4 = ['walk_a', 'walk_b', 'walk_c', 'walk_d'];
const RUN4 = ['run_a', 'run_b', 'run_c', 'run_d'];
const frames = (c: ReturnType<typeof heroCycle>): [string, number][] => c!.steps.map((s) => [s.frame, s.frames]);

describe('D-HW48: the data', () => {
  it('the frame times are data: the walk 8, the run 6, a run on the walk keys 0.6 of the walk (5 frames a key)', () => {
    expect(cycles).toEqual({ walk: 8, run: 6, runFromWalk: 0.6 });
    expect(aliasedRunFrames(cycles)).toBe(5);
    expect(aliasedRunFrames(cycles)).toBeLessThan(cycles.walk);
  });
  it('the validator refuses an unknown key, a frame time that is not a positive whole number, a ratio outside (0, 1) or one that is no faster', () => {
    const bad = (edit: (c: Record<string, unknown>) => void) => () => {
      const raw = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as Record<string, Record<string, unknown>>;
      edit(raw.cycles);
      validateWeaponMotion(raw);
    };
    expect(bad(() => undefined)).not.toThrow();
    expect(bad((c) => { c.jog = 4; })).toThrow(/cycles\.jog: unknown key/);
    expect(bad((c) => { c.walk = 0; })).toThrow(/cycles\.walk/);
    expect(bad((c) => { c.run = 2.5; })).toThrow(/cycles\.run/);
    expect(bad((c) => { c.runFromWalk = 1; })).toThrow(/cycles\.runFromWalk/);
    expect(bad((c) => { c.runFromWalk = 0; })).toThrow(/cycles\.runFromWalk/);
    expect(bad((c) => { c.runFromWalk = 0.99; })).toThrow(/faster than the walk/);
    expect(bad((c) => { delete c.runFromWalk; })).toThrow(/cycles\.runFromWalk/);
  });
});

describe('D-HW48: a synthetic sheet with no run key plays its walk for the run, faster', () => {
  const poses = sheetWith(WALK4);
  it('four walk keys: the run is walk_a .. walk_d at the shorter frame time, shown in the walk animation', () => {
    expect(hasRunKeys(poses)).toBe(false);
    const walk = heroCycle(poses, 'walk', cycles)!;
    const run = heroCycle(poses, 'run', cycles)!;
    expect(frames(walk)).toEqual(WALK4.map((f) => [f, 8]));
    expect(frames(run)).toEqual(WALK4.map((f) => [f, 5]));
    expect(walk).toMatchObject({ anim: 'walk', aliased: false });
    expect(run).toMatchObject({ anim: 'walk', aliased: true });
    // every frame of the aliased run is a frame of the sheet, and the weapon hand rules find its animation
    for (const s of run.steps) {
      expect(poses).toContain(s.frame);
      expect(['walk', 'walk4']).toContain(animationOf(m.weaponHands, s.frame, run.anim));
    }
  });
  it('two walk keys: the run is walk_a, READY, walk_b, READY at the shorter frame time', () => {
    const two = sheetWith(['walk_a', 'walk_b']);
    expect(frames(heroCycle(two, 'walk', cycles))).toEqual([['walk_a', 8], ['ready', 8], ['walk_b', 8], ['ready', 8]]);
    expect(frames(heroCycle(two, 'run', cycles))).toEqual([['walk_a', 5], ['ready', 5], ['walk_b', 5], ['ready', 5]]);
  });
  it('a reader asking for a run key gets the walk key (frameIndex), never READY', () => {
    for (const k of ['a', 'b', 'c', 'd']) {
      expect(runAlias(poses, `run_${k}`)).toBe(`walk_${k}`);
      expect(frameOf(poses, `run_${k}`)).toBe(`walk_${k}`);
      expect(frameIndex(poses, `run_${k}`)).toBe(poses.indexOf(`walk_${k}`));
    }
    expect(runAlias(poses, 'walk_a')).toBeUndefined();
    expect(runAlias(sheetWith(['walk_a', 'walk_b']), 'run_c')).toBeUndefined();   // no walk_c to show
    expect(frameOf(sheetWith(['walk_a', 'walk_b']), 'run_c')).toBe('ready');
  });
  it('the ratio is read from the data, not fixed', () => {
    expect(frames(heroCycle(poses, 'run', { walk: 10, run: 6, runFromWalk: 0.5 }))).toEqual(WALK4.map((f) => [f, 5]));
    expect(frames(heroCycle(poses, 'run', { walk: 1, run: 1, runFromWalk: 0.1 }))).toEqual(WALK4.map((f) => [f, 1]));
  });
  it('a sheet with no walk keys plays neither', () => {
    expect(heroCycle(sheetWith([]), 'walk', cycles)).toBeNull();
    expect(heroCycle(sheetWith([]), 'run', cycles)).toBeNull();
  });
});

describe('D-HW48: a sheet with run keys is unchanged', () => {
  it('synthetic: its own run keys at the run\'s frame time, no alias; a run key is never swapped for a walk key', () => {
    const four = sheetWith([...WALK4, ...RUN4]);
    expect(heroCycle(four, 'run', cycles)).toEqual({ anim: 'run', aliased: false, steps: RUN4.map((frame) => ({ frame, frames: 6 })) });
    const two = sheetWith([...WALK4, 'run_a', 'run_b']);
    expect(frames(heroCycle(two, 'run', cycles))).toEqual([['run_a', 6], ['run_b', 6]]);
    expect(runAlias(two, 'run_c')).toBeUndefined();
    expect(frameOf(two, 'run_c')).toBe('ready');                    // as before: no walk key stands in on such a sheet
    expect(frameOf(four, 'run_a')).toBe('run_a');
  });
  it.each(hwClasses())('%s (the built atlas): the walk and the run are its own keys at 8 and 6 frames, or, with no run key, the alias', (cls) => {
    const poses = posesOf(cls);
    const walk = heroCycle(poses, 'walk', cycles)!;
    const run = heroCycle(poses, 'run', cycles)!;
    expect(walk.steps.every((s) => s.frames === 8 && poses.includes(s.frame))).toBe(true);
    if (hasRunKeys(poses)) {
      expect(run.aliased).toBe(false);
      expect(run.anim).toBe('run');
      expect(run.steps.map((s) => s.frame)).toEqual(poses.includes('run_c') ? RUN4 : ['run_a', 'run_b']);
      expect(run.steps.every((s) => s.frames === 6)).toBe(true);
      for (const f of RUN4) expect(frameOf(poses, f)).toBe(poses.includes(f) ? f : 'ready');
    } else {
      expect(run.aliased).toBe(true);
      expect(frames(run)).toEqual(walk.steps.map((s) => [s.frame, 5]));
    }
  });
  it('every classic class\'s sheet carries run keys: none is aliased (a sheet with no run key is a new class\'s, N5)', () => {
    for (const cls of classicClasses()) expect(hasRunKeys(posesOf(cls)), cls).toBe(true);
  });
});

describe('D-HW48: the Python twin (hero_hw_review.sequences)', () => {
  it('the same walk and run steps for a sheet with run keys, and for the same sheet without them', () => {
    const real = posesOf('warrior');
    const bare = real.filter((p) => !p.startsWith('run_'));
    const code = ['import json, sys', 'sys.path.insert(0, "assets-src")', 'from gen import hero_hw_review as R',
      'print(json.dumps([{k: R.sequences(p)[k][0] for k in ("walk", "run")} for p in json.loads(sys.argv[1])]))'].join('\n');
    const py = JSON.parse(execFileSync('python3', ['-I', '-c', code, JSON.stringify([real, bare])],
      { encoding: 'utf-8', maxBuffer: 1 << 22 })) as Record<'walk' | 'run', [string, number][]>[];
    [real, bare].forEach((poses, i) => {
      expect(py[i].walk).toEqual(frames(heroCycle(poses, 'walk', cycles)));
      expect(py[i].run).toEqual(frames(heroCycle(poses, 'run', cycles)));
    });
    expect(py[1].run).toEqual(WALK4.map((f) => [f, 5]));
  });
});
