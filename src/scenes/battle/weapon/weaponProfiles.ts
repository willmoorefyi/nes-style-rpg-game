/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.2, 2.3, 2.9): a hero's weapon and the drawn keys its attack plays. Pure but for
 * the item lookup of `&weapon=<id>`. The family comes from items.yaml (`ItemData.family`); the profile and the
 * fallback chain from weapon-motion.yaml through `resolveProfile` (src/data/heroProfiles.ts).
 */
import type { ItemData } from '../../../types/index.js';
import type { DrawnProfile, WeaponMotionData } from '../../../types/weapons.js';
import { resolveProfile, sheetProfiles, type Resolved } from '../../../data/heroProfiles.js';

/** What a hero holds: a preview / scenario override (null = bare hands), else `&weapon=`, else its own weapon. */
export function heroWeapon(own: ItemData | null, opts: { override?: ItemData | null; forced?: ItemData | null } = {}): ItemData | null {
  if (opts.override !== undefined) return opts.override;
  if (opts.forced) return opts.forced;
  return own?.type === 'weapon' ? own : null;
}

/** The drawn keys a hero plays: `attack` (the core key) when the motion data is missing. */
export function heroKeys(motion: WeaponMotionData | null, classId: string, weapon: ItemData | null,
  poses: readonly string[]): Resolved {
  if (!motion) return { keys: 'attack', profile: 'attack', fellBack: true };
  return resolveProfile(motion, classId, weapon?.family ?? null, sheetProfiles(poses));
}

/** The class a hero's profile overrides are read for: the sheet id without its `@hw` suffix. */
export function classOfSheet(id: string): string {
  return id.replace(/@hw$/, '');
}

/** The drawn keys of `keys` as a profile (null for the core attack). */
export function drawnOrNull(keys: DrawnProfile | 'attack'): DrawnProfile | null {
  return keys === 'attack' ? null : keys;
}
