/**
 * The escape run's timing (runAwayChoreography.ts; user ruling 2026-12-07: the later games' scurry): who runs, the
 * small stagger in party order, the turn, the ramp to a run faster than a walk, the bob, the dust and the exit.
 */
import { describe, it, expect } from 'vitest';
import { DUST_FRAMES, RUN_ACCEL_FRAMES, RUN_BOB_PX, RUN_EXIT_MARGIN_PX, RUN_MAX_FRAMES, RUN_SPEED_PX, RUN_STAGGER_FRAMES,
  RUN_STEP_FRAMES, RUN_TURN_FRAMES, canRun, dustPuffs, framesToCover, runAwayPlan, runDistance, runnerFrame,
  type RunMember } from '../../../src/scenes/battle/runAwayChoreography.js';

const member = (index: number, over: Partial<RunMember> = {}): RunMember => ({ index, hp: 10, stone: false, distancePx: 500, ...over });

describe('who runs', () => {
  it('the living run; the fallen and the stone stay behind', () => {
    expect(canRun({ hp: 1, stone: false })).toBe(true);
    expect(canRun({ hp: 0, stone: false })).toBe(false);
    expect(canRun({ hp: 5, stone: true })).toBe(false);
    const plan = runAwayPlan([member(0), member(1, { hp: 0 }), member(2, { stone: true }), member(3)]);
    expect(plan.runners.map(r => r.index)).toEqual([0, 3]);
  });

  it('nobody able to run: an empty plan of 0 frames', () => {
    expect(runAwayPlan([member(0, { hp: 0 }), member(1, { stone: true })])).toEqual({ runners: [], total: 0 });
  });
});

describe('the stagger and the timings', () => {
  it('runners start RUN_STAGGER_FRAMES apart in party order, whatever the input order: nearly together', () => {
    const plan = runAwayPlan([member(2), member(0), member(3)]);
    expect(plan.runners.map(r => [r.index, r.start])).toEqual([[0, 0], [2, RUN_STAGGER_FRAMES], [3, 2 * RUN_STAGGER_FRAMES]]);
    expect(RUN_STAGGER_FRAMES).toBeLessThanOrEqual(4);
  });

  it('the run ramps up over RUN_ACCEL_FRAMES, then holds RUN_SPEED_PX (invariant: continuous, increasing)', () => {
    expect(runDistance(0)).toBe(0);
    expect(runDistance(RUN_ACCEL_FRAMES)).toBe(RUN_SPEED_PX * RUN_ACCEL_FRAMES / 2);
    expect(runDistance(RUN_ACCEL_FRAMES + 10) - runDistance(RUN_ACCEL_FRAMES)).toBe(10 * RUN_SPEED_PX);
    for (let t = 1; t < 40; t++) expect(runDistance(t)).toBeGreaterThan(runDistance(t - 1));
    for (const px of [1, 50, 90, 91, 500, 1234]) {
      const n = framesToCover(px);
      expect(runDistance(n)).toBeGreaterThanOrEqual(px);
      expect(runDistance(n - 1)).toBeLessThan(px);
    }
  });

  it('each runner covers its distance plus the margin; the total ends with the last one gone', () => {
    const plan = runAwayPlan([member(0, { distancePx: 500 }), member(1, { distancePx: 400 })]);
    const [a, b] = plan.runners;
    expect(a.distancePx).toBe(500 + RUN_EXIT_MARGIN_PX);
    expect(a.runFrames).toBe(framesToCover(500 + RUN_EXIT_MARGIN_PX));
    expect(plan.total).toBe(Math.max(a.start + RUN_TURN_FRAMES + a.runFrames, b.start + RUN_TURN_FRAMES + b.runFrames));
    expect(plan.total).toBe(25);   // invariant at the current tuning: 4 turn + 21 run (516 px)
  });

  it('a real layout (the 4 slots, about 400-560 px from the edge) is over in well under a second', () => {
    const plan = runAwayPlan([0, 1, 2, 3].map(i => member(i, { distancePx: 560 - 45 * i })));
    expect(plan.total).toBeLessThan(40);
  });

  it('the run never lasts longer than RUN_MAX_FRAMES', () => {
    expect(runAwayPlan([member(0, { distancePx: 100000 })]).total).toBe(RUN_MAX_FRAMES);
  });
});

describe('a runner frame by frame', () => {
  const plan = runAwayPlan([member(0), member(1)]);
  const second = plan.runners[1];
  const run0 = second.start + RUN_TURN_FRAMES;

  it('before its start it still faces the enemies, in place', () => {
    expect(runnerFrame(second, RUN_STAGGER_FRAMES - 1)).toEqual({ turned: false, dx: 0, dy: 0, gone: false });
  });

  it('then it turns and stands for RUN_TURN_FRAMES', () => {
    expect(runnerFrame(second, RUN_STAGGER_FRAMES)).toEqual({ turned: true, dx: 0, dy: 0, gone: false });
    expect(runnerFrame(second, run0)).toEqual({ turned: true, dx: 0, dy: 0, gone: false });
  });

  it('then it scurries right with a quick bob of at most RUN_BOB_PX upward, and is gone past the edge', () => {
    let lastDx = 0;
    for (let t = run0 + 1; t < run0 + second.runFrames; t++) {
      const f = runnerFrame(second, t);
      expect(f.dx).toBeGreaterThan(lastDx);
      expect(f.dy).toBeLessThanOrEqual(0);
      expect(f.dy).toBeGreaterThanOrEqual(-RUN_BOB_PX);
      lastDx = f.dx;
    }
    expect(runnerFrame(second, run0 + RUN_STEP_FRAMES).dy === 0 || runnerFrame(second, run0 + RUN_STEP_FRAMES).dy === -0).toBe(true);
    expect(Math.min(...[1, 2, 3, 4].map(k => runnerFrame(second, run0 + k).dy))).toBeLessThanOrEqual(-RUN_BOB_PX + 1);
    expect(runnerFrame(second, run0 + second.runFrames).gone).toBe(true);
  });

  it('at the total every runner is gone (a skip lands there)', () => {
    for (const r of plan.runners) expect(runnerFrame(r, plan.total, plan.total)).toMatchObject({ gone: true, turned: true });
  });
});

describe('dust at the footfalls', () => {
  const [r] = runAwayPlan([member(0, { distancePx: 2000 })]).runners;
  const run0 = r.start + RUN_TURN_FRAMES;

  it('none while turning or before the first footfall', () => {
    expect(dustPuffs(r, run0)).toEqual([]);
    expect(dustPuffs(r, run0 + RUN_STEP_FRAMES - 1)).toEqual([]);
  });

  it('a puff at each footfall where the runner was, drifting back and fading over DUST_FRAMES', () => {
    const born = dustPuffs(r, run0 + RUN_STEP_FRAMES);
    expect(born).toEqual([{ dx: runDistance(RUN_STEP_FRAMES), life: 0 }]);
    const later = dustPuffs(r, run0 + RUN_STEP_FRAMES + 6);
    expect(later[0].dx).toBeLessThan(born[0].dx);
    expect(later[0].life).toBeCloseTo(6 / DUST_FRAMES);
    expect(dustPuffs(r, run0 + 3 * RUN_STEP_FRAMES).length).toBeLessThanOrEqual(Math.ceil(DUST_FRAMES / RUN_STEP_FRAMES) + 1);
    expect(dustPuffs(r, run0 + RUN_STEP_FRAMES + DUST_FRAMES).some(p => p.dx === runDistance(RUN_STEP_FRAMES))).toBe(false);
  });

  it('no dust once the run is over', () => {
    expect(dustPuffs(r, 50, 50)).toEqual([]);
  });
});
