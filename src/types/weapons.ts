/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.2, 2.3): weapon families, motion profiles and the drawn keys of each profile.
 * The family is a weapon's gameplay tag (`items.yaml` `family`); a profile is how a hero uses it in battle.
 */

/** FF1's families, then Remix's (P6). */
export const WEAPON_FAMILIES = ['sword', 'katana', 'great_sword', 'rapier', 'knife', 'axe', 'hammer', 'staff',
  'nunchaku', 'claw', 'spear', 'bow', 'gun', 'instrument', 'tome', 'tool'] as const;
export type WeaponFamily = typeof WEAPON_FAMILIES[number];

export const MOTION_PROFILES = ['slash', 'heavy', 'thrust', 'bludgeon', 'flail', 'punch', 'bow', 'gun'] as const;
export type MotionProfile = typeof MOTION_PROFILES[number];

/** The three drawn keys of each profile, in play order; the second is the contact frame. `bludgeon` draws none: it
 *  plays the `slash` keys (`KEYS_FROM`). */
export const PROFILE_KEYS = {
  slash: ['wind', 'strike', 'follow'],
  heavy: ['raise', 'strike', 'follow'],
  thrust: ['draw', 'lunge', 'recover'],
  flail: ['wind', 'whirl', 'snap'],
  punch: ['chamber', 'jab', 'recover'],
  bow: ['draw', 'hold', 'release'],
  gun: ['aim', 'fire', 'recover'],
} as const;
export type DrawnProfile = keyof typeof PROFILE_KEYS;
export const KEYS_FROM: Partial<Record<MotionProfile, DrawnProfile>> = { bludgeon: 'slash' };

/** A profile's atlas frame name, e.g. `slash_strike`. */
export type ProfileFrame = { [P in DrawnProfile]: `${P}_${typeof PROFILE_KEYS[P][number]}` }[DrawnProfile];

/** The fallback chain's last step: the core key every sheet has. */
export type ChainStep = MotionProfile | 'attack';

export interface ProfileMotion {
  /** Whether the hero runs in to the target (melee) or acts from its place (bow, gun). */
  advance: boolean;
  /** Frames each drawn key shows, in play order (60 fps). */
  frames: [number, number, number];
  /** The hit effect `profileEffects` draws on the contact frame. */
  effect: 'slash' | 'impact' | 'stab' | 'blunt' | 'whip' | 'punch' | 'claw' | 'arrow' | 'shot';
}

/** `assets/data/weapon-motion.yaml`. */
export interface WeaponMotionData {
  /** Each family's default profile. */
  families: Record<WeaponFamily, MotionProfile>;
  profiles: Record<MotionProfile, ProfileMotion>;
  /** The profile a hero with no weapon uses. */
  unarmed: MotionProfile;
  /** Tried in order after the wanted profile when a sheet lacks its keys; always ends on `attack`. */
  fallback: ChainStep[];
  /** Per class: family -> profile overrides (U3), and the weapon its party-creation preview shows. */
  classes: Record<string, { override?: Partial<Record<WeaponFamily, MotionProfile>>; preview?: string }>;
}
