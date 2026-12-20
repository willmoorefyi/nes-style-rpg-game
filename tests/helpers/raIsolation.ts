/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 6, "Isolation test"): what a classic hero's Fight shows, read through the same
 * functions the battle view calls (`heroKeys`, `profileFrame`, `frameOf`). One row per class, weapon and bare hands:
 * `profile>keys[!]|<the five choreography poses' frames>`. The pinned copy is tests/fixtures/ra/classicAttack.json,
 * written from the code as it stood before pass RA's moves (E2, E3).
 */
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import { heroKeys } from '../../src/scenes/battle/weapon/weaponProfiles.js';
import { profileFrame } from '../../src/scenes/battle/weapon/profileChoreography.js';
import { frameOf } from '../../src/scenes/battle/weapon/heroFrames.js';
import type { CharacterClassData, ItemData } from '../../src/types/index.js';
import type { WeaponMotionData } from '../../src/types/weapons.js';

const read = (p: string): unknown => parse(readFileSync(p, 'utf-8'));
export const ITEMS = read('assets/data/items.yaml') as ItemData[];
export const CLASSES = read('assets/data/classes.yaml') as CharacterClassData[];
export const RAW_MOTION = read('assets/data/weapon-motion.yaml') as Record<string, unknown>;
export const MOTION: WeaponMotionData = validateWeaponMotion(read('assets/data/weapon-motion.yaml'));
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf-8')) as
  { sheets: Record<string, { poses?: string[] }> };

/** The attack choreography's poses (attackChoreography.ts), in the order a lunge shows them. */
export const CHOREO = ['atk_wind1', 'atk_wind2', 'atk_mid', 'attack', 'atk_follow'] as const;

/** The classic 12: the originals of classes.yaml. */
export const CLASSIC = CLASSES.filter((c) => c.copyOf === undefined).map((c) => c.id);

/** The frames of class `cls`'s `@hw` sheet. */
export function sheetPoses(cls: string): string[] {
  const poses = atlas.sheets[`${cls}@hw`]?.poses;
  if (!poses) throw new Error(`no ${cls}@hw sheet in the battle atlas`);
  return poses;
}

/** Every weapon `cls` can equip (items.yaml order). */
export function weaponsOf(cls: string): ItemData[] {
  return ITEMS.filter((i) => i.type === 'weapon' && i.usableBy.includes(cls));
}

/** One pinned row: what `cls` plays with `weapon` (null: bare hands) on sheet frames `poses`. */
export function attackRow(motion: WeaponMotionData, cls: string, weapon: ItemData | null, poses: readonly string[]): string {
  const r = heroKeys(motion, cls, weapon, poses);
  const frames = CHOREO.map((p) => frameOf(poses, profileFrame(p, r.keys)));
  return `${r.profile}>${r.keys}${r.fellBack ? '!' : ''}|${frames.join(',')}`;
}

/** The table of every classic class: {class: {weapon id | unarmed: row}}. */
export function classicTable(motion: WeaponMotionData = MOTION): Record<string, Record<string, string>> {
  return Object.fromEntries(CLASSIC.map((cls) => {
    const poses = sheetPoses(cls);
    const rows = [...weaponsOf(cls), null].map((w) => [w?.id ?? 'unarmed', attackRow(motion, cls, w, poses)]);
    return [cls, Object.fromEntries(rows)];
  }));
}
