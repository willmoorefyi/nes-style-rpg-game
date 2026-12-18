/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.9 "Hit effect"): the contact effect of a hero's attack, from its weapon's
 * profile (weapon-motion.yaml `profiles.<p>.effect`). Pure. The slash drawing itself (actionNumbers.slashTargets, the
 * colossus `slashBox`) is unchanged in P1; `effectFor` names what P3 draws (D-HW16).
 */
import type { ItemData } from '../../../types/index.js';
import type { ProfileMotion, WeaponMotionData } from '../../../types/weapons.js';
import { profileFor, sheetProfiles } from '../../../data/heroProfiles.js';

export type HitEffect = ProfileMotion['effect'];

/** The effect of `classId` attacking with `weapon` (bare hands: the unarmed profile's); `slash` without data.
 *  D-HW43: `poses` (the hero's sheet frames) picks the step of the family's list the sheet plays (a staff on the heavy
 *  keys: `impact`); without them the list's last, guaranteed step (the staff: `blunt`). */
export function effectFor(motion: WeaponMotionData | null, classId: string, weapon: Pick<ItemData, 'family'> | null,
  poses?: readonly string[]): HitEffect {
  if (!motion) return 'slash';
  const p = profileFor(motion, classId, weapon?.family ?? null, poses && sheetProfiles(poses));
  return motion.profiles[p]?.effect ?? 'slash';
}

/** The tint an effect takes from the weapon's element (none: white). */
export function effectTint(weapon: Pick<ItemData, 'element'> | null): number {
  switch (weapon?.element) {
    case 'fire': return 0xff8040;
    case 'ice': return 0x80d0ff;
    case 'lightning': return 0xffff60;
    default: return 0xffffff;
  }
}
