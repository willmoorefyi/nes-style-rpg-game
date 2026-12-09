/**
 * Fh test 3 (docs/BESTIARY_PLAN.md 4): the loop driver with the real EnemyPoseController (no PixiJS).
 */
import { describe, it, expect } from 'vitest';
import { EnemyPoseController } from '../../../src/scenes/battle/EnemyPoseController.js';
import { BestiaryLoop, steps, type LoopCaps } from '../../../src/scenes/bestiary/bestiaryAnim.js';
import { flipFrameAt, flipLength } from '../../../src/scenes/bestiary/bestiaryFlip.js';

const CFG = { order: ['attack', 'hurt', 'cast', 'daze'] as const, firstBreak: 30, idleBreak: 60, dazeHold: 144 };
const GOBLIN: LoopCaps = { hasCast: false, hasDaze: false, hasSpells: false };
const GARLAND: LoopCaps = { hasCast: true, hasDaze: true, hasSpells: false };

/** A loop over a real pose controller; `frame()` is one bestiary frame (driver, then poses), returning the step. */
function rig(caps: LoopCaps, cfg: { heavy?: boolean; hasCast?: boolean } = {}) {
  const poses = new EnemyPoseController(1);
  poses.configure(0, { lungePx: 24, hasCast: cfg.hasCast ?? caps.hasCast, heavy: cfg.heavy ?? false });
  const dazed: boolean[] = [];
  let isDazed = false;
  const loop = new BestiaryLoop(poses, { attack: () => poses.playAttack(0, { travel: 0, rise: 0 }),
    setDazed: (on) => { isDazed = on; } }, CFG);
  const frame = (dt = 1): string => {
    loop.update(dt);
    poses.update(dt);
    dazed.push(isDazed);
    return loop.current;
  };
  /** Run until the step changes; returns [new step, frames spent in the old one]. */
  const runUntilChange = (limit = 2000): [string, number] => {
    const from = loop.current;
    for (let n = 1; n <= limit; n++) if (frame() !== from) return [loop.current, n];
    throw new Error(`stuck in ${from}`);
  };
  /** A new entry is shown on a frame (the scene shows it, then updates the preview): that frame is the break's first. */
  const show = (c: LoopCaps): void => { loop.start(c); frame(); };
  show(caps);
  return { poses, loop, frame, runUntilChange, dazed, show };
}

describe('bestiary loop', () => {
  it('goblin: first break 30, attack for its totalFrames, 60 idle, hurt, 60 idle, attack (two cycles)', () => {
    const r = rig(GOBLIN);
    expect(r.runUntilChange()).toEqual(['attack', 30]);
    const total = r.poses.attackTiming(0).totalFrames;
    for (let cycle = 0; cycle < 2; cycle++) {
      expect(r.runUntilChange()).toEqual(['break', total]);
      expect(r.runUntilChange()).toEqual(['hurt', 60]);
      const [, hurt] = r.runUntilChange();
      expect(hurt).toBeGreaterThan(0);
      expect(r.loop.current).toBe('break');
      expect(r.runUntilChange()).toEqual(['attack', 60]);
    }
  });

  it('garland caps: attack, hurt, cast, daze (144 frames dazed), attack', () => {
    const r = rig(GARLAND, { heavy: true });
    const seen: string[] = [];
    let dazeFrames = 0;
    while (seen.filter((s) => s === 'attack').length < 2) {
      const [step, n] = r.runUntilChange();
      if (step !== 'break') seen.push(step);
      if (step === 'break' && seen[seen.length - 1] === 'daze') dazeFrames = n;
    }
    expect(seen).toEqual(['attack', 'hurt', 'cast', 'daze', 'attack']);
    expect(dazeFrames).toBe(144);
    expect(r.dazed.filter(Boolean)).toHaveLength(144);
  });

  it('a goblin with no real daze frames has no daze step; cast needs a cast frame or spells', () => {
    expect(steps(CFG.order, GOBLIN)).toEqual(['attack', 'hurt']);
    expect(steps(CFG.order, { ...GOBLIN, hasSpells: true })).toEqual(['attack', 'hurt', 'cast']);
    expect(steps(CFG.order, GARLAND)).toEqual(['attack', 'hurt', 'cast', 'daze']);
  });

  it('Z in a break starts the next step on the same frame; during an attack it waits for idle and never cuts it', () => {
    const r = rig(GOBLIN);
    r.frame();
    r.loop.skip();
    expect(r.loop.current).toBe('attack');
    const total = r.poses.attackTiming(0).totalFrames;
    r.frame();
    r.loop.skip();
    let n = 1;
    while (r.frame() === 'attack') n++;
    expect(n).toBe(total);
    expect(r.loop.current).toBe('hurt');
  });

  it('Shift: no step starts in 300 frames; Shift again resumes', () => {
    const r = rig(GOBLIN);
    r.loop.togglePause();
    for (let i = 0; i < 300; i++) expect(r.frame()).toBe('break');
    r.loop.togglePause();
    expect(r.frame()).toBe('attack');
  });

  it('a new entry restarts with the 30-frame first break', () => {
    const r = rig(GOBLIN);
    for (let i = 0; i < 100; i++) r.frame();
    r.show(GOBLIN);
    expect(r.loop.current).toBe('break');
    expect(r.runUntilChange()).toEqual(['attack', 30]);
  });

  it('a dt of 0 (step mode) never advances a break', () => {
    const r = rig(GOBLIN);
    for (let i = 0; i < 500; i++) expect(r.frame(0)).toBe('break');
  });

  it('EF-D: an orbit sheet (chaos) turns its orbs in every idle break, and its attack plays the key frames', () => {
    const r = rig(GARLAND, { heavy: false });
    r.poses.configure(0, { orbit: 16 });
    const poses = new Set<string>();
    while (r.loop.current === 'break') { poses.add(r.poses.state(0).pose); r.frame(); }
    expect([...poses].every((p) => /^idle(_b)?_o\d+$/.test(p))).toBe(true);
    expect(poses.size).toBeGreaterThanOrEqual(4);                // the 30-frame first break: 5 steps
    expect(r.loop.current).toBe('attack');
    r.frame();
    expect(r.poses.state(0).pose).not.toMatch(/_o\d+$/);
  });
});

describe('bestiary loop: the drawn special and charge stances (MSR, 2026-12-10)', () => {
  const FULL = ['attack', 'hurt', 'cast', 'special', 'charge', 'daze'] as const;
  const DRAGON: LoopCaps = { hasCast: false, hasDaze: true, hasSpells: false, hasSpecial: true, hasCharge: true };

  it('special and charge are steps only for a sheet with their frames', () => {
    expect(steps(FULL, GARLAND)).toEqual(['attack', 'hurt', 'cast', 'daze']);
    expect(steps(FULL, DRAGON)).toEqual(['attack', 'hurt', 'special', 'charge', 'daze']);
    expect(steps(FULL, { ...GOBLIN, hasCharge: true })).toEqual(['attack', 'hurt', 'charge']);
  });

  it('flipbook lengths: charge pulses 4 times (96 frames), special runs wind, held special, release, recover (82)', () => {
    expect(flipLength('charge')).toBe(96);
    expect(flipLength('special')).toBe(82);
    expect([0, 11, 12, 23, 24, 95, 200].map((t) => flipFrameAt('charge', t)))
      .toEqual(['charge', 'charge', 'charge_b', 'charge_b', 'charge', 'charge_b', 'charge_b']);
    expect([0, 13, 14, 53, 54, 67, 68, 81].map((t) => flipFrameAt('special', t)))
      .toEqual(['spc_wind', 'spc_wind', 'special', 'special', 'spc_release', 'spc_release', 'spc_recover', 'spc_recover']);
  });

  it('the loop plays special then charge for their lengths, showing each flipbook frame, then an idle break', () => {
    const poses = new EnemyPoseController(1);
    poses.configure(0, { lungePx: 24, hasCast: false, heavy: false });
    const cfg = { order: ['special', 'charge'] as const, firstBreak: 30, idleBreak: 60, dazeHold: 144 };
    const loop = new BestiaryLoop(poses, { attack: () => undefined, setDazed: () => undefined }, cfg);
    loop.start(DRAGON);
    const shown: Record<string, string[]> = { special: [], charge: [] };
    const frames: Record<string, number> = { special: 0, charge: 0 };
    let guard = 0;
    while (frames.charge === 0 || loop.current === 'charge') {
      loop.update(1);
      poses.update(1);
      const step = loop.current;
      if (step === 'special' || step === 'charge') {
        frames[step]++;
        const f = loop.flipFrame()!;
        if (shown[step][shown[step].length - 1] !== f) shown[step].push(f);
        expect(loop.currentLabel()).toBe(step);
      } else expect(loop.flipFrame()).toBeNull();
      if (++guard > 1000) throw new Error('stuck');
    }
    expect(frames).toEqual({ special: 82, charge: 96 });
    expect(shown.special).toEqual(['spc_wind', 'special', 'spc_release', 'spc_recover']);
    expect(shown.charge).toEqual(['charge', 'charge_b', 'charge', 'charge_b', 'charge', 'charge_b', 'charge', 'charge_b']);
    expect(loop.current).toBe('break');
  });

  it('Z ends a flipbook at once; dt 0 never advances it', () => {
    const poses = new EnemyPoseController(1);
    const loop = new BestiaryLoop(poses, { attack: () => undefined, setDazed: () => undefined },
      { order: ['charge', 'special'], firstBreak: 0, idleBreak: 60, dazeHold: 144 });
    loop.start(DRAGON);
    loop.update(1);
    expect(loop.current).toBe('charge');
    for (let i = 0; i < 300; i++) loop.update(0);
    expect(loop.current).toBe('charge');
    loop.skip();
    expect(loop.current).toBe('special');
  });
});
