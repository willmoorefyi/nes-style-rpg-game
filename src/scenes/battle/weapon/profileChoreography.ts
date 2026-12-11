/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.2, 2.9): a motion profile's frames in play order and how the attack
 * choreography's poses map onto them. Pure.
 *
 * In battle the attack styles (lunge, dash, leap) keep their timing and offsets (attackChoreography.ts); each pose
 * they name is translated onto the profile's drawn keys by `profileFrame` (D-HW12). `profileSequence` is the profile's
 * own timeline (weapon-motion.yaml `frames`), played by the in-place preview loop (`heroMotionPreview.ts`).
 */
import { PROFILE_KEYS, type DrawnProfile, type ProfileMotion } from '../../../types/weapons.js';

/** The attack choreography's party poses that a profile replaces. */
const ATTACK_POSES = ['atk_wind1', 'atk_wind2', 'atk_mid', 'attack', 'atk_follow'] as const;

/** The frame a choreography pose shows with profile `keys` (`attack`: the core key, the pose unchanged). */
export function profileFrame(pose: string, keys: DrawnProfile | 'attack'): string {
  if (keys === 'attack' || !(ATTACK_POSES as readonly string[]).includes(pose)) return pose;
  const [k1, k2, k3] = PROFILE_KEYS[keys];
  switch (pose) {
    case 'atk_wind1': return `${keys}_b1`;
    case 'atk_wind2': case 'atk_mid': return `${keys}_${k1}`;
    case 'attack': return `${keys}_${k2}`;
    default: return `${keys}_${k3}`;      // atk_follow
  }
}

/** The contact frame (the hit lands) of a profile. */
export function contactFrame(keys: DrawnProfile | 'attack'): string {
  return keys === 'attack' ? 'attack' : `${keys}_${PROFILE_KEYS[keys][1]}`;
}

export interface SequenceStep { frame: string; frames: number; contact?: true }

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
