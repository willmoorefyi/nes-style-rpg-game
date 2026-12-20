/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.2, 2.3, 2.9): a hero's weapon and the drawn keys its attack plays. Pure but for
 * the item lookup of `&weapon=<id>`. The family comes from items.yaml (`ItemData.family`); the profile and the
 * fallback chain from weapon-motion.yaml through `resolveProfile` (src/data/heroProfiles.ts).
 */
import type { ItemData } from '../../../types/index.js';
import type { DrawnProfile, MoveKeys, WeaponMotionData } from '../../../types/weapons.js';
import { resolveProfile, sheetProfiles, type Resolved } from '../../../data/heroProfiles.js';
import { moveKeyCount, moveKeys, resolveMove, sheetHasMove, type ResolvedMove } from '../../../data/attackMoves.js';

/** The keys an attack plays: a profile's, a move's (pass RA), or the core attack key. */
export type AttackKeys = DrawnProfile | MoveKeys | 'attack';

/** What a hero's attack plays. Pass RA: `move` is the move its class and weapon resolve to (none: a class without
 *  attack moves); `keys` are the move's own when the sheet carries them, else the profile chain's (`profile`,
 *  `fellBack`: as `resolveProfile`). */
export interface HeroKeys extends Omit<Resolved, 'keys'> { keys: AttackKeys; move?: ResolvedMove }

/** What a hero holds: a preview / scenario override (null = bare hands), else `&weapon=`, else its own weapon. */
export function heroWeapon(own: ItemData | null, opts: { override?: ItemData | null; forced?: ItemData | null } = {}): ItemData | null {
  if (opts.override !== undefined) return opts.override;
  if (opts.forced) return opts.forced;
  return own?.type === 'weapon' ? own : null;
}

/** The drawn keys a hero plays: `attack` (the core key) when the motion data is missing.
 *  Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): a class with attack moves plays its move's keys (`mv_<id>`) when the
 *  sheet carries them; on a sheet without them the family's profile chain, down to the core attack key, as a class
 *  without moves. Pass RA-F: a sheet carries a move when it has every key the move draws (3 to 6). */
export function heroKeys(motion: WeaponMotionData | null, classId: string, weapon: ItemData | null,
  poses: readonly string[]): HeroKeys {
  if (!motion) return { keys: 'attack', profile: 'attack', fellBack: true };
  const chain = resolveProfile(motion, classId, weapon?.family ?? null, sheetProfiles(poses));
  const move = resolveMove(motion, classId, weapon?.family ?? null);
  if (!move) return chain;
  return sheetHasMove(poses, move.id, moveKeyCount(move.move)) ? { ...chain, keys: moveKeys(move.id), fellBack: false, move } : { ...chain, move };
}

/** The class a hero's profile overrides are read for: the sheet id without its `@hw` suffix. */
export function classOfSheet(id: string): string {
  return id.replace(/@hw$/, '');
}

/** The drawn keys of `keys` as a profile (null for the core attack). */
export function drawnOrNull(keys: DrawnProfile | 'attack'): DrawnProfile | null {
  return keys === 'attack' ? null : keys;
}
