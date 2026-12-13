/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md D-HW34): the idle hold. Pure. A weapon of an `idleHold.families` family
 * (weapon-motion.yaml; the family is the item's `family` in items.yaml) is drawn upright on the standing-hold frames
 * (`idleHold.frames`): at the hold angle, its axis through the drawn fist, slid along that axis until its foot rests on
 * the sheet's soles row. Every other weapon and frame keeps its recorded grip (placeWeapon). The Python twin that the
 * review sheets use is assets-src/gen/hero_hw_hold.py.
 * D-HW35: the kneel frames hold it too, and a class may override the hold point per frame (the thief's front fist).
 */
import type { IdleHoldData, WeaponFamily } from '../../../types/weapons.js';
import { ANGLE_STEP, angleIndex, placeWeapon, type Grip, type Placement, type WeaponFrame } from './gripPlacement.js';

/** A class's resolved hold: the angle, the axis shift (native px), the head room the plant needs, and (D-HW35) the
 *  hold point and z-order that replace the recorded grip's. */
export interface HeldPose { angle: number; dx: number; minHead: number; fist?: [number, number]; z?: 'front' | 'back' }

/** Below this |sin a| the axis is (nearly) level and cannot be slid down to the ground. */
const LEVEL = 1e-6;

/** The hold of sheet class `cls` on frame `frame` with a weapon of `family`, or null (the recorded grip applies). */
export function idleHoldFor(hold: IdleHoldData | undefined, cls: string, frame: string,
  family: WeaponFamily | undefined): HeldPose | null {
  if (!hold || !family || !hold.families.includes(family) || !hold.frames.includes(frame)) return null;
  const c = hold.classes[cls] ?? {};
  // Lookup order, field by field: the class's override of this frame, then the class's own, then the default.
  const f = c.frames?.[frame] ?? {};
  const pose: HeldPose = { angle: f.angle ?? c.angle ?? hold.angle, dx: f.dx ?? c.dx ?? 0, minHead: hold.minHead };
  const fist = f.fist ?? c.fist;
  const z = f.z ?? c.z;
  if (fist) pose.fist = fist;
  if (z) pose.z = z;
  return pose;
}

/** Where the held weapon goes (body local px, `scale` per native px), and whether its foot is on the ground. */
export function placeHeld(g: Grip, h: HeldPose, frames: readonly WeaponFrame[], scale: number,
  footRow: number): (Placement & { planted: boolean }) | null {
  const index = angleIndex({ angle: h.angle });
  const f = frames[index];
  if (!f) return null;
  const a = (index * ANGLE_STEP * Math.PI) / 180;
  if (Math.abs(Math.sin(a)) < LEVEL) {         // a level axis never meets the ground: the normal placement
    const p = placeWeapon(g, frames, scale);
    return p ? { ...p, planted: false } : null;
  }
  const [, , w, fh, gx, gy] = f;
  const fx = (h.fist ? h.fist[0] : g.x) + h.dx;
  const fy = h.fist ? h.fist[1] : g.y;
  const z = h.z ?? g.z;
  // The soles' row (`footRow`, the sheet's last drawn row) ends at footRow + 1: that edge is the ground line.
  const ground = footRow + 1;
  // A weapon frame is cut tight, so its bottom edge is the weapon's lowest px. Start with the frame's grip point on
  // the fist, then slide the frame along its own axis by s (toward the foot: +s * (cos a, sin a) in screen px, y
  // down; the axis runs from the foot to the head at angle a) until that bottom edge meets the ground.
  const s = (ground - fh - (fy - gy)) / Math.sin(a);
  let x = Math.round(fx - gx + s * Math.cos(a));
  let y = ground - fh;
  const planted = fy - y >= h.minHead;
  if (!planted) {                              // too short to reach the fist from the floor: upright at its own grip
    x = Math.round(fx - gx);
    y = fy - gy;
  }
  const px = x * scale;
  const py = y * scale;
  return { index, x: px, y: py, z, planted, box: { x: px, y: py, width: w * scale, height: fh * scale } };
}
