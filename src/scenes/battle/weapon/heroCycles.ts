/**
 * Pass HW, D-HW48 (docs/HERO_WEAPON_PLAN.md; decision N5 of docs/HERO_NEW_CLASS_ART_PLAN.md, user 2026-12-18): the
 * walk and run cycles of a `<class>@hw` sheet, built from its `poses`. Pure.
 * The walk: a four-key sheet (D-HW42) plays walk_a .. walk_d, a two-key sheet walk_a, READY, walk_b, READY. The run:
 * the sheet's own run keys (run_a .. run_d, or run_a, run_b) when it has any; a sheet drawn with NO run key (the new
 * classes: no run sheet) plays its walk cycle for the run at a shorter frame time, `runFromWalk` of the walk's
 * (weapon-motion.yaml `cycles`). The classic 12 carry run keys, so theirs are untouched.
 * `anim` is the weaponHands animation the frames are shown in (HeroWeaponView.show): an aliased run shows walk frames,
 * so the walk's weapon hand holds. Python twin: assets-src/gen/hero_hw_review.py `sequences`.
 */
import type { CyclesData } from '../../../types/weapons.js';
import type { SequenceStep } from './profileChoreography.js';

export type CycleKind = 'walk' | 'run';

export interface HeroCycle {
  /** The weaponHands animation its frames play in: `walk` or `run` (`walk` for an aliased run). */
  anim: CycleKind;
  /** The loop, each step a frame of the sheet and its length (60 fps frames). */
  steps: SequenceStep[];
  /** True when a run plays the walk keys (the sheet has no run key). */
  aliased: boolean;
}

const KEYS = ['a', 'b', 'c', 'd'] as const;

/** Whether the sheet draws a run of its own (any `run_*` frame). */
export function hasRunKeys(poses: readonly string[]): boolean {
  return poses.some((p) => p.startsWith('run_'));
}

/** The frame a sheet without run keys shows for run key `name` (`run_a` -> `walk_a`), or undefined: not a run key,
 *  the sheet has run keys of its own, or it lacks that walk key. */
export function runAlias(poses: readonly string[], name: string): string | undefined {
  if (!name.startsWith('run_') || hasRunKeys(poses)) return undefined;
  const walk = `walk_${name.slice(4)}`;
  return poses.includes(walk) ? walk : undefined;
}

/** The frame time (60 fps frames a key) of a run played on the walk keys: `runFromWalk` of the walk's, at least 1. */
export function aliasedRunFrames(cycles: CyclesData): number {
  return Math.max(1, Math.round(cycles.walk * cycles.runFromWalk));
}

/** The walk keys of a sheet in cycle order (four keys, else walk_a, READY, walk_b, READY); null without walk keys. */
export function walkFrames(poses: readonly string[]): string[] | null {
  const four = KEYS.map((k) => `walk_${k}`);
  if (four.every((f) => poses.includes(f))) return four;
  const two = ['walk_a', 'ready', 'walk_b', 'ready'];
  return two.every((f) => poses.includes(f)) ? two : null;
}

function runFrames(poses: readonly string[]): string[] | null {
  const four = KEYS.map((k) => `run_${k}`);
  if (four.every((f) => poses.includes(f))) return four;
  const two = ['run_a', 'run_b'];
  return two.every((f) => poses.includes(f)) ? two : null;
}

/** The walk or run loop of a sheet whose frames are `poses`; null when the sheet cannot play it (no walk keys). */
export function heroCycle(poses: readonly string[], kind: CycleKind, cycles: CyclesData): HeroCycle | null {
  const step = (frames: number) => (frame: string): SequenceStep => ({ frame, frames });
  if (kind === 'run' && hasRunKeys(poses)) {
    const run = runFrames(poses);
    return run ? { anim: 'run', steps: run.map(step(cycles.run)), aliased: false } : null;
  }
  const walk = walkFrames(poses);
  if (!walk) return null;
  return kind === 'walk' ? { anim: 'walk', steps: walk.map(step(cycles.walk)), aliased: false }
    : { anim: 'walk', steps: walk.map(step(aliasedRunFrames(cycles))), aliased: true };
}
