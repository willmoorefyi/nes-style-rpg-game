/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.2, 2.9): a motion profile's frames in play order and how the attack
 * choreography's poses map onto them. Pure.
 *
 * In battle the attack styles (lunge, dash, leap) keep their timing and offsets (attackChoreography.ts); each pose
 * they name is translated onto the profile's drawn keys by `profileFrame` (D-HW12). `profileSequence` is the profile's
 * own timeline (weapon-motion.yaml `frames`), played by the in-place preview loop (`heroMotionPreview.ts`).
 */
import { PROFILE_KEYS, type DrawnProfile, type MoveKeys, type ProfileMotion } from '../../../types/weapons.js';
import type { MoveStep, NamedStepFrame, OverlayState } from '../../../types/attackMoves.js';
import { isMoveKeys } from '../../../data/attackMoves.js';

type Keys = DrawnProfile | MoveKeys | 'attack';

/** The three key names of `keys` in play order: a profile's own (`wind`, `strike`, `follow`), a move's `k1` .. `k3`. */
export function keyNames(keys: DrawnProfile | MoveKeys): readonly [string, string, string] {
  return isMoveKeys(keys) ? ['k1', 'k2', 'k3'] : PROFILE_KEYS[keys];
}

/** The attack choreography's party poses that a profile replaces. */
const ATTACK_POSES = ['atk_wind1', 'atk_wind2', 'atk_mid', 'attack', 'atk_follow'] as const;

/** The frame a choreography pose shows with profile `keys` (`attack`: the core key, the pose unchanged). */
export function profileFrame(pose: string, keys: Keys): string {
  if (keys === 'attack' || !(ATTACK_POSES as readonly string[]).includes(pose)) return pose;
  const [k1, k2, k3] = keyNames(keys);
  switch (pose) {
    case 'atk_wind1': return `${keys}_b1`;
    case 'atk_wind2': case 'atk_mid': return `${keys}_${k1}`;
    case 'attack': return `${keys}_${k2}`;
    default: return `${keys}_${k3}`;      // atk_follow
  }
}

/** The contact frame (the hit lands) of a profile. */
export function contactFrame(keys: Keys): string {
  return keys === 'attack' ? 'attack' : `${keys}_${keyNames(keys)[1]}`;
}

/** `overlay` (pass RA E6): the overlay state a move's step shows (none: the class's rest state); `named` (E8): the
 *  item's own frame an `overlay: named` step shows. */
export interface SequenceStep { frame: string; frames: number; contact?: true; overlay?: OverlayState; named?: NamedStepFrame }

/** Bridge frames hold this long in the preview timeline. */
export const BRIDGE_FRAMES = 4;

/** ready -> b1 -> k1 -> k2 (contact) -> b2 -> k3 -> b3 -> ready, timed by the profile's `frames`. */
export function profileSequence(keys: DrawnProfile, motion: ProfileMotion, hold = 12): SequenceStep[] {
  const [k1, k2, k3] = PROFILE_KEYS[keys];
  const [f1, f2, f3] = motion.frames;
  return [
    { frame: 'ready', frames: hold },
    { frame: `${keys}_b1`, frames: BRIDGE_FRAMES },
    { frame: `${keys}_${k1}`, frames: f1 },
    { frame: `${keys}_${k2}`, frames: f2, contact: true },
    { frame: `${keys}_b2`, frames: BRIDGE_FRAMES },
    { frame: `${keys}_${k3}`, frames: f3 },
    { frame: `${keys}_b3`, frames: BRIDGE_FRAMES },
  ];
}

/** The three steps of a profile's own timing (weapon-motion.yaml `profiles.<p>.frames`), as a move's sequence. */
export function profileSteps(motion: ProfileMotion): MoveStep[] {
  return motion.frames.map((frames, i) => ({ key: (i + 1) as 1 | 2 | 3, frames }));
}

/** Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1, E9): a move's sequence as the in-place preview loop plays it on `keys`:
 *  READY, the bridge in (`b1`, before a first key 1), each step's key (`hit`, 1-based: the contact step), the bridge
 *  `b2` between a key 2 and a key 3 that follows it, the bridge out (`b3`, after a last key 3). On the core attack
 *  key (`attack`: a sheet without the keys) the steps show the core poses and there is no bridge but the wind-up.
 *  With a profile's three steps and `hit` 2 this is `profileSequence`. */
export function moveSequence(keys: Keys, steps: readonly MoveStep[], hit: number, hold = 12): SequenceStep[] {
  const core = ['atk_wind2', 'attack', 'atk_follow'];
  const key = (k: 1 | 2 | 3): string => (keys === 'attack' ? core[k - 1] : `${keys}_${keyNames(keys)[k - 1]}`);
  const bridge = (n: 1 | 2 | 3): SequenceStep[] => (keys === 'attack'
    ? (n === 1 ? [{ frame: 'atk_wind1', frames: BRIDGE_FRAMES }] : []) : [{ frame: `${keys}_b${n}`, frames: BRIDGE_FRAMES }]);
  const out: SequenceStep[] = [{ frame: 'ready', frames: hold }];
  steps.forEach((s, i) => {
    if (i === 0 && s.key === 1) out.push(...bridge(1));
    if (i > 0 && s.key === 3 && steps[i - 1].key === 2) out.push(...bridge(2));
    out.push({ frame: key(s.key), frames: s.frames, ...(i === hit - 1 ? { contact: true as const } : {}), ...(s.overlay ? { overlay: s.overlay } : {}), ...(s.frame ? { named: s.frame } : {}) });
  });
  if (steps[steps.length - 1]?.key === 3) out.push(...bridge(3));
  return out;
}

export function sequenceLength(seq: readonly SequenceStep[]): number {
  return seq.reduce((n, s) => n + s.frames, 0);
}

/** The step `t` frames into a looping sequence. */
export function sequenceAt(seq: readonly SequenceStep[], t: number): SequenceStep {
  const n = sequenceLength(seq);
  let u = ((Math.floor(t) % n) + n) % n;
  for (const s of seq) {
    if (u < s.frames) return s;
    u -= s.frames;
  }
  return seq[seq.length - 1];
}
