/**
 * The escape run, pure (no PixiJS). On a successful Run the living heroes turn their backs on the enemies and scurry
 * off the right edge, as in the later games of the series (user ruling 2026-12-07; the original itself only turned them):
 * nearly together (a small stagger in party order), a quick ramp to a run faster than a walk, a short quick bob per
 * step and a puff of dust at each footfall. `runAwayPlan` picks the runners (living, not stone); `runnerFrame` is a
 * runner's offset at time t and `dustPuffs` its live puffs, in frames of 60 Hz `dt` (BattleScene.update has already
 * scaled `dt` by the battle-speed boost). The turn is a horizontal mirror of the ready pose (docs/RUN_AWAY.md).
 */

/** Frames a runner stands turned (mirrored) before it bolts. */
export const RUN_TURN_FRAMES = 4;
/** Frames between one runner's start and the next's, in party order: nearly together. */
export const RUN_STAGGER_FRAMES = 3;
/** Top speed (screen px per frame); a walk across the battle plain is about a third of it. */
export const RUN_SPEED_PX = 30;
/** Frames from standing to top speed (linear ramp). */
export const RUN_ACCEL_FRAMES = 6;
/** One scurrying step (frames): the figure rises and lands once per step. */
export const RUN_STEP_FRAMES = 5;
/** Peak of the bob (screen px, upward). */
export const RUN_BOB_PX = 6;
/** Past the screen edge before a runner counts as gone. */
export const RUN_EXIT_MARGIN_PX = 16;
/** A dust puff's life (frames) and how far it drifts back (screen px) over it. */
export const DUST_FRAMES = 12;
export const DUST_DRIFT_PX = 24;
/** Never longer than this, whatever the layout: the run must never hold the battle's end. */
export const RUN_MAX_FRAMES = 120;

/** A party slot as the scene sees it: its index, whether it may run, and how far it has to go to leave the screen. */
export interface RunMember { index: number; hp: number; stone: boolean; distancePx: number }

export interface RunnerPlan { index: number; start: number; runFrames: number; distancePx: number }

export interface RunPlan { runners: RunnerPlan[]; total: number }

/** Who runs: a member with HP left and not turned to stone (the fallen and the stone stay behind). */
export function canRun(m: Pick<RunMember, 'hp' | 'stone'>): boolean {
  return m.hp > 0 && !m.stone;
}

/** Distance covered after `run` frames of running (the ramp, then top speed). */
export function runDistance(run: number): number {
  if (run <= 0) return 0;
  const a = RUN_ACCEL_FRAMES;
  if (run <= a) return (RUN_SPEED_PX * run * run) / (2 * a);
  return (RUN_SPEED_PX * a) / 2 + RUN_SPEED_PX * (run - a);
}

/** Frames of running needed to cover `px`. */
export function framesToCover(px: number): number {
  const a = RUN_ACCEL_FRAMES;
  const ramp = (RUN_SPEED_PX * a) / 2;
  if (px <= ramp) return Math.ceil(Math.sqrt((2 * a * px) / RUN_SPEED_PX));
  return Math.ceil(a + (px - ramp) / RUN_SPEED_PX);
}

/** The runners in party order, each `RUN_STAGGER_FRAMES` after the last; `total` is when the last one is gone. */
export function runAwayPlan(members: readonly RunMember[]): RunPlan {
  const runners = members.filter(canRun).sort((a, b) => a.index - b.index).map((m, k) => {
    const distancePx = Math.max(0, m.distancePx) + RUN_EXIT_MARGIN_PX;
    return { index: m.index, start: k * RUN_STAGGER_FRAMES, runFrames: framesToCover(distancePx), distancePx };
  });
  const end = runners.reduce((t, r) => Math.max(t, r.start + RUN_TURN_FRAMES + r.runFrames), 0);
  return { runners, total: Math.min(end, RUN_MAX_FRAMES) };
}

export interface RunnerFrame { turned: boolean; dx: number; dy: number; gone: boolean }

/** A runner at time t: still facing the enemies before its start, turned for RUN_TURN_FRAMES, then scurrying off. */
export function runnerFrame(r: RunnerPlan, t: number, total = Infinity): RunnerFrame {
  if (t >= total) return { turned: true, dx: r.distancePx, dy: 0, gone: true };
  const local = t - r.start;
  if (local < 0) return { turned: false, dx: 0, dy: 0, gone: false };
  const run = local - RUN_TURN_FRAMES;
  if (run <= 0) return { turned: true, dx: 0, dy: 0, gone: false };
  const dx = Math.min(r.distancePx, runDistance(run));
  const dy = -Math.round(Math.abs(Math.sin((Math.PI * run) / RUN_STEP_FRAMES)) * RUN_BOB_PX);
  return { turned: true, dx, dy, gone: dx >= r.distancePx };
}

/** A dust puff: where it was kicked up (the runner's dx then, minus its drift since) and its age in [0, 1). */
export interface DustPuff { dx: number; life: number }

/** The runner's live puffs at time t: one at each footfall (every RUN_STEP_FRAMES of running), each for DUST_FRAMES. */
export function dustPuffs(r: RunnerPlan, t: number, total = Infinity): DustPuff[] {
  if (t >= total) return [];
  const run = t - r.start - RUN_TURN_FRAMES;
  const out: DustPuff[] = [];
  for (let k = 1; k * RUN_STEP_FRAMES <= run; k++) {
    const at = k * RUN_STEP_FRAMES;
    const age = run - at;
    const kicked = runDistance(at);
    if (age >= DUST_FRAMES || kicked >= r.distancePx) continue;
    const life = age / DUST_FRAMES;
    out.push({ dx: kicked - DUST_DRIFT_PX * life, life });
  }
  return out;
}
