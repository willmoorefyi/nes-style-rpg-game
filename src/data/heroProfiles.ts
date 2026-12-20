/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.2, 2.3; D-HW43: ordered profile lists per family): the class x profile matrix
 * and the fallback chain, pure. The one
 * place the matrix is computed: `npm run hero-profiles` prints it for the art tools, `heroProfiles.test.ts` pins it,
 * and the battle view resolves a hero's attack motion through `resolveProfile`.
 */
import type { CharacterClassData, ItemData } from '../types/index.js';
import {
  KEYS_FROM, PROFILE_KEYS, type ChainStep, type DrawnProfile, type MotionProfile, type WeaponFamily, type WeaponMotionData,
} from '../types/weapons.js';
import type { MovePath, MovePlace } from '../types/attackMoves.js';
import { classFamiliesOf, moveFamilies, sheetMoves } from './attackMoves.js';

export interface ClassProfiles {
  /** Weapon families the class can equip (Classic `usableBy`, through `copyOf`). */
  families: WeaponFamily[];
  /** Profiles its gear and bare hands reach (overrides applied; every step of a family's list, D-HW43). */
  profiles: MotionProfile[];
  /** Profiles whose keys its sheet must carry (`bludgeon` -> `slash`): the LAST step of each family's list, the
   *  guaranteed one, and bare hands. */
  drawn: DrawnProfile[];
  /** D-HW43: the keys of the earlier steps of its lists that `drawn` does not hold: played when the sheet has them. */
  optional: DrawnProfile[];
  /** D-HW43: what each family (and `unarmed`) plays on the class's sheet; only when the sheet's frames were given. */
  resolved?: Partial<Record<WeaponFamily | 'unarmed', Resolved>>;
  /** Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): the class's attack moves; only for a class with an `attackMoves` row. */
  moves?: MoveSummary[];
  /** Pass RA: the families the class uses in Remix (`classFamilies`); only for a class with a row. */
  classFamilies?: WeaponFamily[];
}

/** One move of a class: the frames its sheet must carry (`keys`; the bridges are generated), and whether the sheet
 *  given carries them (`drawn`; false without a sheet). */
export interface MoveSummary {
  id: string; families: WeaponFamily[]; path: MovePath; place: MovePlace; keys: string[]; frames: number[];
  fallback: boolean; drawn: boolean;
}

export interface Resolved {
  /** The drawn keys to play, or `attack` (the core key) at the chain's end. */
  keys: DrawnProfile | 'attack';
  /** The profile whose motion (timing, advance, effect) plays: a step of the family's own list, unless the chain fell back. */
  profile: MotionProfile | 'attack';
  /** True only when the result came from the global `fallback`, not from a later step of the family's own list. */
  fellBack: boolean;
}

/** D-HW43: the ordered profiles a class tries for a family (its override, else the family's; bare hands when `family`
 *  is null), most wanted first. Never empty; its last step is the one every sheet of the class must carry. */
export function profileChain(motion: WeaponMotionData, classId: string, family: WeaponFamily | null): MotionProfile[] {
  if (family === null) return [motion.unarmed];
  const own = motion.classes[classId]?.override?.[family] ?? motion.families[family];
  return Array.isArray(own) ? own : [own];
}

/** The profile a class uses for a family (or bare hands when `family` is null): the first step of its list whose keys
 *  `sheetHas` carries, else (and with no sheet given) the list's last step, the guaranteed one. */
export function profileFor(motion: WeaponMotionData, classId: string, family: WeaponFamily | null,
  sheetHas?: ReadonlySet<DrawnProfile>): MotionProfile {
  const chain = profileChain(motion, classId, family);
  return (sheetHas && chain.find((p) => sheetHas.has(drawnOf(p)))) || chain[chain.length - 1];
}

/** The drawn keys a profile plays (`bludgeon` plays the `slash` keys). */
export function drawnOf(p: MotionProfile): DrawnProfile {
  return KEYS_FROM[p] ?? (p as DrawnProfile);
}

const sorted = <T extends string>(xs: Iterable<T>, order: readonly string[]): T[] =>
  [...new Set(xs)].sort((a, b) => order.indexOf(a) - order.indexOf(b));

/** The matrix. `sheets`: per class id, its sheet's frame names (the atlas's `<class>@hw` poses); a class given one
 *  also gets `resolved`. */
export function classProfiles(items: readonly ItemData[], classes: readonly CharacterClassData[],
  motion: WeaponMotionData, sheets: Readonly<Record<string, readonly string[]>> = {}): Record<string, ClassProfiles> {
  const famOrder = Object.keys(motion.families);
  const profOrder = Object.keys(motion.profiles);
  const keyOrder = Object.keys(PROFILE_KEYS);
  const out: Record<string, ClassProfiles> = {};
  for (const c of classes) {
    const equipAs = c.copyOf ?? c.id;
    const families = sorted(items.flatMap((i) => (i.type === 'weapon' && i.family && i.usableBy.includes(equipAs)
      ? [i.family] : [])), famOrder);
    const chains = [...families, null].map((f) => profileChain(motion, c.id, f));
    const drawn = sorted(chains.map((ch) => drawnOf(ch[ch.length - 1])), keyOrder);
    const optional = sorted(chains.flat().map(drawnOf).filter((k) => !drawn.includes(k)), keyOrder);
    out[c.id] = { families, profiles: sorted(chains.flat(), profOrder), drawn, optional };
    const poses = sheets[c.id];
    const row = motion.attackMoves?.[c.id];
    const fams = classFamiliesOf(motion, c.id);
    if (fams) out[c.id].classFamilies = fams;
    if (row) {
      const have = sheetMoves(poses ?? []);
      out[c.id].moves = Object.entries(row.moves).map(([id, m]) => ({ id, families: [...moveFamilies(m)], path: m.path, place: m.place,
        keys: [1, 2, 3].map((k) => `mv_${id}_k${k}`), frames: m.sequence.map((s) => s.frames), fallback: id === row.fallback,
        drawn: have.has(id) }));
    }
    if (!poses) continue;
    const has = sheetProfiles(poses);
    out[c.id].resolved = Object.fromEntries([...families, null].map((f) => [f ?? 'unarmed', resolveProfile(motion, c.id, f, has)]));
  }
  return out;
}

/** The first step of the family's own list (D-HW43) the sheet carries, else the first step of the global fallback
 *  chain it carries (`fellBack`); always ends on `attack`. */
export function resolveProfile(motion: WeaponMotionData, classId: string, family: WeaponFamily | null,
  sheetHas: ReadonlySet<DrawnProfile>): Resolved {
  for (const step of profileChain(motion, classId, family)) {
    const k = drawnOf(step);
    if (sheetHas.has(k)) return { keys: k, profile: step, fellBack: false };
  }
  for (const step of motion.fallback) {
    if (step === 'attack') break;
    const k = drawnOf(step);
    if (sheetHas.has(k)) return { keys: k, profile: step, fellBack: true };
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
