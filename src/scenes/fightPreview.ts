/**
 * The ATK a member's Fight deals, for the numbers outside battle (the Equip screen's preview, the shop's and the Item
 * menu's comparisons): the main hand's strike, plus the off hand's only when the Fight plays a `place: dual` move
 * (plan E13 of docs/REMIX_ATTACK_PLAN.md). The move is the main weapon's family's (weapon-motion.yaml `attackMoves`):
 * a sky captain's knife swoops and a blade dancer's whip lashes, both `place: held`, so a second weapon worn with
 * them does not strike and is not counted. The motion data is the battle view's (`weaponArt`); where a class has an
 * off-hand strike (Remix) the field loads it as it opens (`loadFightMoves`). Before it is loaded every second weapon
 * counts, as in a battle without it.
 */
import { fightAttack, type MemberView } from '../battle/CombatStats.js';
import { fightIsDual } from '../data/attackMoves.js';
import { ClassRegistry } from '../data/ClassRegistry.js';
import { weaponArt } from '../rendering/WeaponArt.js';
import type { WeaponMotionData } from '../types/weapons.js';

export type FightMoves = Pick<WeaponMotionData, 'attackMoves'> | null;

/** Loads the motion data when some class's second weapon can strike (the records of the mode in play: Classic's
 *  carry no `offhandStrike`, and its first battle loads the data for itself). A failure is logged by the loader; the
 *  numbers then count both hands. */
export function loadFightMoves(): Promise<void> {
  return ClassRegistry.getAll().some((c) => c.offhandStrike !== undefined) ? weaponArt.load() : Promise.resolve();
}

/** The loaded motion data's moves (null before the first load). */
export const fightMoves = (): FightMoves => weaponArt.motion;

/** `fightAttack` of `c` as worn (or as a what-if view), on the move its Fight plays. */
export function previewAttack(c: MemberView, motion: FightMoves = fightMoves()): number {
  return fightAttack(c, fightIsDual(motion, c.classData.id, c.getEquipped('weapon'), c.getEquipped('shield')));
}
