/**
 * Pass RG (docs/REMIX_GEAR_PLAN.md 11): the attack of a weapon used from the hero's place (weapon-motion.yaml
 * `advance: false`: a thrown chakram, later the bow and the gun). The hero winds up, steps into the release and
 * stays; `thrown` is where the weapon is, from the hand, on its way to the target (the contact frame: the advance's
 * last) and, on the return, back to the hand. Pure. A profile with no `projectile` plays the poses and shows nothing.
 */
import type { AttackFrame, AttackReach } from './attackChoreography.js';

export const RANGED_WIND = 12;
export const RANGED_FLIGHT = 14;
export const RANGED_FRAMES = RANGED_WIND + RANGED_FLIGHT;
/** The hero's step into the throw, px. */
export const RANGED_STEP = 8;
/** How far past the melee reach the weapon flies (into the target's body), px. */
export const RANGED_BITE = 40;

const clamp01 = (p: number) => Math.max(0, Math.min(1, p));
const arc = (p: number, h: number) => -h * Math.sin(Math.PI * clamp01(p));

/** Pose and offsets `t` frames into the ranged attack; from RANGED_WIND the weapon is in the air. */
export function rangedAdvanceAt(t: number, reach: AttackReach): AttackFrame {
  if (t < RANGED_WIND) {
    const p = clamp01(t / RANGED_WIND);
    return { dx: RANGED_STEP * p, dy: 0, pose: p < 0.4 ? 'atk_wind1' : p < 0.8 ? 'atk_wind2' : 'atk_mid' };
  }
  const p = clamp01((t - RANGED_WIND) / RANGED_FLIGHT);
  return { dx: RANGED_STEP - 2 * RANGED_STEP * clamp01(p * 4), dy: 0, pose: 'attack',
    thrown: { dx: -(reach.dx + RANGED_BITE) * p, dy: reach.dy * p + arc(p, 10) } };
}

/** The way back over `frames`: the hero steps back to the line; the weapon flies from where it was back to the hand. */
export function rangedReturnAt(from: AttackFrame, t: number, frames: number): AttackFrame {
  const p = clamp01(t / frames);
  if (p >= 1) return { dx: 0, dy: 0, pose: 'ready' };
  const f: AttackFrame = { dx: from.dx * (1 - p), dy: from.dy * (1 - p), pose: p < 0.6 ? 'atk_follow' : 'ready' };
  if (from.thrown) f.thrown = { dx: from.thrown.dx * (1 - p), dy: from.thrown.dy * (1 - p) + arc(p, 10), back: true };
  return f;
}
