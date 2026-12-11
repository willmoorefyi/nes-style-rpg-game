/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.2, 2.3): the class x profile matrix and the fallback chain, pure. The one
 * place the matrix is computed: `npm run hero-profiles` prints it for the art tools, `heroProfiles.test.ts` pins it,
 * and the battle view resolves a hero's attack motion through `resolveProfile`.
 */
import type { CharacterClassData, ItemData } from '../types/index.js';
import {
  KEYS_FROM, PROFILE_KEYS, type ChainStep, type DrawnProfile, type MotionProfile, type WeaponFamily, type WeaponMotionData,
} from '../types/weapons.js';

export interface ClassProfiles {
  /** Weapon families the class can equip (Classic `usableBy`, through `copyOf`). */
  families: WeaponFamily[];
  /** Profiles its gear and bare hands reach (overrides applied). */
  profiles: MotionProfile[];
  /** Profiles whose keys its sheet must carry (`bludgeon` -> `slash`). */
  drawn: DrawnProfile[];
}

/** The profile a class uses for a family (or bare hands when `family` is null). */
export function profileFor(motion: WeaponMotionData, classId: string, family: WeaponFamily | null): MotionProfile {
  if (family === null) return motion.unarmed;
  return motion.classes[classId]?.override?.[family] ?? motion.families[family];
}

/** The drawn keys a profile plays (`bludgeon` plays the `slash` keys). */
export function drawnOf(p: MotionProfile): DrawnProfile {
  return KEYS_FROM[p] ?? (p as DrawnProfile);
}

const sorted = <T extends string>(xs: Iterable<T>, order: readonly string[]): T[] =>
  [...new Set(xs)].sort((a, b) => order.indexOf(a) - order.indexOf(b));

export function classProfiles(items: readonly ItemData[], classes: readonly CharacterClassData[],
  motion: WeaponMotionData): Record<string, ClassProfiles> {
  const famOrder = Object.keys(motion.families);
  const profOrder = Object.keys(motion.profiles);
  const out: Record<string, ClassProfiles> = {};
  for (const c of classes) {
    const equipAs = c.copyOf ?? c.id;
    const families = sorted(items.flatMap((i) => (i.type === 'weapon' && i.family && i.usableBy.includes(equipAs)
      ? [i.family] : [])), famOrder);
    const profiles = sorted([...families.map((f) => profileFor(motion, c.id, f)), profileFor(motion, c.id, null)], profOrder);
    const drawn = sorted(profiles.map(drawnOf), Object.keys(PROFILE_KEYS));
    out[c.id] = { families, profiles, drawn };
  }
  return out;
}

export interface Resolved {
  /** The drawn keys to play, or `attack` (the core key) at the chain's end. */
  keys: DrawnProfile | 'attack';
  /** The profile whose motion (timing, advance, effect) plays: the wanted one, unless the chain fell back. */
  profile: MotionProfile | 'attack';
  fellBack: boolean;
}

/** The wanted profile, else the first step of the fallback chain the sheet carries; always ends on `attack`. */
export function resolveProfile(motion: WeaponMotionData, classId: string, family: WeaponFamily | null,
  sheetHas: ReadonlySet<DrawnProfile>): Resolved {
  const want = profileFor(motion, classId, family);
  const chain: ChainStep[] = [want, ...motion.fallback];
  for (const step of chain) {
    if (step === 'attack') return { keys: 'attack', profile: 'attack', fellBack: true };
    const k = drawnOf(step);
    if (sheetHas.has(k)) return { keys: k, profile: step, fellBack: step !== want };
  }
  return { keys: 'attack', profile: 'attack', fellBack: true };
}

/** A sheet's drawn profiles, read from its atlas frame names (`slash_wind`, ...): a profile counts when all its keys are there. */
export function sheetProfiles(frames: Iterable<string>): Set<DrawnProfile> {
  const have = new Set(frames);
  return new Set((Object.keys(PROFILE_KEYS) as DrawnProfile[])
    .filter((p) => PROFILE_KEYS[p].every((k) => have.has(`${p}_${k}`))));
}

export type { ChainStep };
