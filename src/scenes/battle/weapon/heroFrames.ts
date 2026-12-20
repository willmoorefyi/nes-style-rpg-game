/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.8): the frame names of a hero sheet and how a reader finds one. Pure.
 * A sheet with its own `poses` (a `<class>@hw` sheet) is read by name: the wanted frame, else its `POSE_FALLBACK`
 * keyframe, else `ready`. A sheet without `poses` reads the global list, as before.
 * D-HW48 (decision N5): a sheet drawn with no run key shows its walk key for a run key (`run_a` -> `walk_a`).
 */
import { POSE_FALLBACK, type BattlePose } from '../../../rendering/CharacterAtlas.js';
import type { MoveKeys, ProfileFrame } from '../../../types/weapons.js';
import { runAlias } from './heroCycles.js';

/** The ATB keys a redrawn sheet carries (read by the Remix ATB, not by today's engine). */
export const ATB_FRAMES = ['ready_gauge', 'victory_b', 'defend', 'walk_a', 'walk_b', 'walk_c', 'walk_d', 'offhand',
  'chant_b', 'item', 'evade', 'run_a', 'run_b', 'run_c', 'run_d'] as const;   // walk_c/d, run_c/d: a four-key sheet (D-HW42)
export type AtbFrame = typeof ATB_FRAMES[number];

/** A profile's bridge frames: `<p>_b1` ready -> k1, `<p>_b2` k2 -> k3, `<p>_b3` k3 -> ready. Pass RA: a move's are
 *  `mv_<id>_b1` .. `b<n>` (docs/REMIX_ATTACK_PLAN.md 5.1; pass RA-F: up to six keys, `b<i>` from key i on). */
export type BridgeFrame = `${'slash' | 'heavy' | 'thrust' | 'flail' | 'punch' | 'bow' | 'gun'}_b${1 | 2 | 3}` | `${MoveKeys}_b${1 | 2 | 3 | 4 | 5 | 6}`;

export type HeroFrame = BattlePose | ProfileFrame | BridgeFrame | AtbFrame;

/** The column of `name` in `poses`: the frame itself, else (a run key on a sheet with no run keys) its walk key, else
 *  its keyframe fallback, else `ready` (else column 0). */
export function frameIndex(poses: readonly string[], name: string): number {
  let i = poses.indexOf(name);
  if (i >= 0) return i;
  const walk = runAlias(poses, name);
  if (walk !== undefined) return poses.indexOf(walk);
  const fb = POSE_FALLBACK[name as BattlePose];
  if (fb) i = poses.indexOf(fb);
  if (i >= 0) return i;
  return Math.max(0, poses.indexOf('ready'));
}

/** The frame name a reader gets for `name` on a sheet whose frames are `poses`. */
export function frameOf(poses: readonly string[], name: string): string {
  return poses[frameIndex(poses, name)] ?? 'ready';
}
