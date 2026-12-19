/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md D-HW39, the hammer carry, user ruling 2026-12-13: "a wielder holding a big hammer
 * in one hand would hold near the head, with most of the shaft disappearing behind the body"): the carry grip. Pure.
 * A weapon of a `carryGrip.families` family (weapon-motion.yaml; the hammer family) is gripped near its head on the
 * frames of the `carryGrip.animations` (idle and walk): the weapon slides along its own axis so the drawn fist sits
 * `fraction` of its length from the foot (0.8: the hand just below the head, the haft trailing back from it), turned
 * to the class's per-frame `angles` (degrees, a key `<frame>@<animation>` wins inside that animation) about the same
 * fist. Every other frame keeps the normal haft grip. It reuses the midpoint grip's slide (midGrip.ts `midFrames`,
 * `midGrip`), so the ground rule reads the moved frames the same way. Python twin: assets-src/gen/hero_hw_mid.py
 * `carry_for`.
 */
import type { CarryGripData, WeaponFamily } from '../../../types/weapons.js';
import { classRow } from '../../../data/classRows.js';
import type { MidPose } from './midGrip.js';

/** The carry grip of sheet class `cls` on `frame` inside animation `anim` with a weapon of `family`, or null. */
export function carryGripFor(c: CarryGripData | undefined, cls: string, frame: string,
  family: WeaponFamily | undefined, anim: string | undefined): MidPose | null {
  if (!c || !family || anim === undefined || !c.families.includes(family) || !c.animations.includes(anim)) return null;
  const angles = classRow(c.classes, cls)?.angles;         // D-HW48: its own row, else its `copyOf` class's
  const angle = angles?.[`${frame}@${anim}`] ?? angles?.[frame];
  return angle === undefined ? { fraction: c.fraction } : { fraction: c.fraction, angle };
}
