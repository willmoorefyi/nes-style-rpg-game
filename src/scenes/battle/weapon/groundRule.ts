/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md D-HW36): the ground rule. Pure. A placed angled weapon whose lowest px would sit
 * more than `tolerance` native px below the ground line (the soles' bottom edge, footRow + 1) is turned about its
 * grip point toward the nearer level, one 11.25-degree art step at a time (the art has 32 angles), until it rests
 * within the tolerance; after the turn it may slide along its own axis by up to `slide` native px to rest the low end
 * on the line. It never turns past level nor more than `maxTurn`; a weapon that still sinks at that limit stays there.
 * A weapon that does not sink is never moved. The callers leave out `drop` grips, named frames (the nunchaku) and the
 * planted hold (idleHold.ts). The Python twin that the review sheets use is assets-src/gen/hero_hw_ground.py.
 */
import type { GroundRuleData } from '../../../types/weapons.js';
import { ANGLE_STEP, WEAPON_ANGLES, type Placement, type WeaponFrame } from './gripPlacement.js';

/** Below this |sin| an axis is (nearly) level: it has no low end to lift. */
const LEVEL = 1e-6;
const EPS = 1e-9;
const rad = (deg: number): number => (deg * Math.PI) / 180;

/** Native px the weapon of frame `f` with its top-left at row `y` (rounded as drawn) sinks below the ground line. */
export function sinkOf(y: number, f: WeaponFrame, footRow: number): number {
  return Math.round(y) + f[3] - (footRow + 1);
}

/** The rule of a taut chain (a flail's whole sprite on a move's hit key): no dip is tolerated. The 4 px a rigid
 *  weapon may dip (the user, 2026-12-12) reads on a taut chain as a flail driven into the ground. */
export function tautRule(rule: GroundRuleData | undefined): GroundRuleData | undefined {
  return rule && { ...rule, tolerance: 0 };
}

/** `p` (body local px, `scale` per native px) rested on the ground, or `p` itself when it does not sink. */
export function restOnGround(p: Placement, frames: readonly WeaponFrame[], scale: number, footRow: number,
  rule: GroundRuleData | undefined): Placement {
  const f0 = frames[p.index];
  if (!rule || !f0 || p.index < 0) return p;
  const x0 = p.x / scale;
  const y0 = p.y / scale;
  if (sinkOf(y0, f0, footRow) <= rule.tolerance) return p;      // not below the line: untouched
  const a = p.index * ANGLE_STEP;
  if (Math.abs(Math.sin(rad(a))) < LEVEL) return p;              // already level: nothing to turn
  // The grip point (cell native px) stays on the fist: every turned frame is placed with its own grip point there.
  const fx = x0 + f0[4];
  const fy = y0 + f0[5];
  // The low end's direction (0 = screen-left, 90 = up, y up): the head's when it points down (sin a < 0), else the
  // foot's, opposite the head. Turning the low end turns the whole weapon by the same step.
  const d = Math.sin(rad(a)) < 0 ? a : (a + 180) % 360;
  // Toward the nearer level: a low end pointing down-left (270 < d < 360) turns up to 360 (screen-left, +1 step), one
  // pointing down-right (180 < d < 270) to 180 (-1 step); straight down (270) turns to the hero's front, screen-left.
  const dir = d >= 270 ? 1 : -1;
  const toLevel = Math.round((dir > 0 ? 360 - d : d - 180) / ANGLE_STEP);
  const steps = Math.min(toLevel, Math.floor(rule.maxTurn / ANGLE_STEP + EPS));
  // The fewest steps k (0 first: a slide alone may do) that bring the low end within the tolerance; at the limit the
  // last step is kept with as much slide as the cap allows (a small dip left rather than a broken wrist).
  for (let k = 0; k <= steps; k++) {
    const index = (((p.index + dir * k) % WEAPON_ANGLES) + WEAPON_ANGLES) % WEAPON_ANGLES;
    const f = frames[index];
    if (!f) return p;
    const [, , w, h, gx, gy] = f;
    const x = Math.round(fx - gx);
    const y = Math.round(fy - gy);
    const need = Math.ceil(sinkOf(y, f, footRow) - rule.tolerance - EPS);   // whole px the low end must rise
    // The slide runs along the axis toward its high end: lifting by `lift` px moves it lift / |sin| px along the
    // axis, so the cap allows floor(slide * |sin|) px of lift; dx is the slide's level part.
    const sd = Math.sin(rad(d + dir * k * ANGLE_STEP));      // < 0: the low end points down; 0 at level
    const cd = Math.cos(rad(d + dir * k * ANGLE_STEP));
    const room = Math.abs(sd) < LEVEL ? 0 : Math.floor(rule.slide * Math.abs(sd) + EPS);
    if (need <= room || k === steps) {
      const lift = Math.max(0, Math.min(need, room));
      // The weapon moves opposite its low end: screen (cos d, sin d) per unit along the axis, with screen y down
      // (the low end itself points along (-cos d, -sin d) in screen px).
      const dx = lift ? Math.round((lift * cd) / Math.abs(sd)) : 0;
      const px = (x + dx) * scale;
      const py = (y - lift) * scale;
      return { index, x: px, y: py, z: p.z, box: { x: px, y: py, width: w * scale, height: h * scale } };
    }
  }
  return p;
}
