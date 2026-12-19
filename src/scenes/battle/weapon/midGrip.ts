/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md D-HW37, the staff handling rules, user ruling 2026-12-12): the midpoint grip.
 * Pure. A weapon of a `midGrip.families` family (weapon-motion.yaml; the staff family) is held at its midpoint on every
 * frame that is not a planted hold (idleHold.ts) or a `drop` grip: the weapon slides along its own axis so the drawn
 * fist sits `fraction` of the pole's length from its foot (0.5: half the pole each side of the hand). The recorded grip
 * (the fist point, the angle) is unchanged; only the weapon frame's own grip point moves. A frame may also `flip` the
 * staff end for end about the hand (the same line through the fist, the head on the other side), so the head travels
 * a continuous arc through an animation (rule S5). The Python twin that the review sheets use is
 * assets-src/gen/hero_hw_mid.py.
 * Rules S9-S11 (hw-weapons-v2, D-HW37 "Staff handling rules"): the per-frame fraction and the `flip` are retired (the
 * staff slid through the hand and swapped ends between frames). The fist's place along the pole is one fraction per
 * class (0.5, or 0.4-0.6 with a visual reason) on every frame, the head stays the head, and a face crossing or an angle
 * jump is solved by the staff's own angle on that frame: `midGrip.classes.<cls>.angles.<frame>` (degrees, the 32-angle
 * grid), which replaces the recorded grip's angle for a staff only, turning it about the same fist.
 */
import type { MidGripData, WeaponFamily } from '../../../types/weapons.js';
import { classRow } from '../../../data/classRows.js';
import { ANGLE_STEP, angleIndex, type Grip, type WeaponFrame } from './gripPlacement.js';

/** A frame's resolved midpoint grip: the fist's place along the pole (0 = foot, 1 = head), constant per class (S9),
 *  and the staff's own angle on this frame (S11; degrees), or undefined for the recorded grip's angle. */
export interface MidPose { fraction: number; angle?: number }

/** The midpoint grip of sheet class `cls` on frame `frame` with a weapon of `family`, or null (the recorded grip).
 *  D-HW38: `anim` (the animation the frame plays in, or undefined): an `angles` key `<frame>@<anim>` wins over the
 *  frame's own. */
export function midGripFor(m: MidGripData | undefined, cls: string, frame: string,
  family: WeaponFamily | undefined, anim?: string): MidPose | null {
  if (!m || !family || !m.families.includes(family)) return null;
  const c = classRow(m.classes, cls) ?? {};                // D-HW48: its own row, else its `copyOf` class's
  // S9: one fraction per class (its own, else the default) on every frame; S11: the frame's staff angle, if any.
  const angle = (anim !== undefined ? c.angles?.[`${frame}@${anim}`] : undefined) ?? c.angles?.[frame];
  return angle === undefined ? { fraction: c.fraction ?? m.fraction } : { fraction: c.fraction ?? m.fraction, angle };
}

/** The frames of a 32-angle weapon with each grip point moved along the weapon's axis to `fraction` of its length
 *  from the foot, rounded to whole px (Math.round, as the Python twin). The length and the recorded grip's distance
 *  from the head are read off the level frame (index 0: the head at its left edge, x 0, the foot at its right edge),
 *  which every other frame rotates. */
export function midFrames(frames: readonly WeaponFrame[], fraction: number): WeaponFrame[] {
  const f0 = frames[0];
  if (!f0) return [...frames];
  const length = f0[2];
  // s: how far the grip point moves toward the head (native px along the axis); negative moves it toward the foot.
  const s = f0[4] - (1 - fraction) * length;
  return frames.map((f, i) => {
    const a = (i * ANGLE_STEP * Math.PI) / 180;
    // The head points along (-cos a, -sin a) in screen px (0 = screen-left, 90 = up, y down).
    return [f[0], f[1], f[2], f[3], Math.round(f[4] - s * Math.cos(a)), Math.round(f[5] - s * Math.sin(a))];
  });
}

const cache = new WeakMap<readonly WeaponFrame[], Map<number, WeaponFrame[]>>();

/** midFrames, memoised per frame list and fraction (the placement runs on every shown frame). */
export function midFramesCached(frames: readonly WeaponFrame[], fraction: number): WeaponFrame[] {
  let byFraction = cache.get(frames);
  if (!byFraction) cache.set(frames, (byFraction = new Map()));
  let out = byFraction.get(fraction);
  if (!out) byFraction.set(fraction, (out = midFrames(frames, fraction)));
  return out;
}

/** The grip the midpoint weapon is placed at: the recorded one, at the frame's staff angle when it has one (S11: the
 *  pole turned about the same fist; it never turns end for end, S10), and on a
 *  two-hand grip (a recorded `second` fist) anchored at the fist nearer the head (rule S4: the lead hand at the
 *  midpoint, the other between it and the foot; both lie on the recorded line, which was measured through both). */
export function midGrip(g: Grip, pose: MidPose): Grip {
  const a = pose.angle === undefined ? angleIndex(g) : angleIndex({ angle: pose.angle });
  const out: Grip = { ...g, a, angle: a * ANGLE_STEP };
  if (g.second) {
    const r = (a * ANGLE_STEP * Math.PI) / 180;
    // The second fist's distance from the first along the head direction (-cos, -sin): > 0 is nearer the head.
    const t = -(g.second[0] - g.x) * Math.cos(r) - (g.second[1] - g.y) * Math.sin(r);
    if (t > 0) { out.x = g.second[0]; out.y = g.second[1]; }
  }
  return out;
}
