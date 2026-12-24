/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): which move a class plays for a weapon, pure. A class with an
 * `attackMoves` row (weapon-motion.yaml) plays the move whose `families` lists the equipped weapon's family; a family
 * in no move plays the class's `fallback` move with the grips of its `fallbackGroup`; bare hands play the move that
 * lists `claw`, else the fallback move with no weapon drawn. A class without a row (the classic 12) resolves to null
 * and keeps the family-to-profile map, the random path and the one slash (src/data/heroProfiles.ts).
 * A row is the class's own: it is not read through `copyOf` (a move's keys are drawn on the class's own sheet).
 */
import { moveFrames, type AttackMove, type MoveProjectile } from '../types/attackMoves.js';
import { WEAPON_FAMILIES, type HoldGroup, type MoveKeys, type WeaponFamily, type WeaponMotionData } from '../types/weapons.js';

export interface ResolvedMove {
  id: string;
  move: AttackMove;
  /** True when no move lists the family (or bare hands with no claw move): the class's fallback move plays. */
  fallback: boolean;
  /** The hold group a weapon without its own hold table on the sheet uses (the class's `fallbackGroup`); with
   *  `groupOnly` (a fallback) the weapon takes that group's grips whatever its family. */
  group: HoldGroup;
  groupOnly: boolean;
  /** False for bare hands: nothing is drawn in the hand. */
  overlay: boolean;
  /** The move's projectile; always null on a fallback and for bare hands. */
  projectile: MoveProjectile | null;
  /** The class's overlay state outside a move. */
  rest: 'shown' | 'hidden';
}

type Moves = Pick<WeaponMotionData, 'attackMoves'>;
const own = <T>(o: Record<string, T> | undefined, k: string): T | undefined =>
  (o && Object.prototype.hasOwnProperty.call(o, k) ? o[k] : undefined);

/** The families a move plays for (`any`: every family). */
export const moveFamilies = (m: Pick<AttackMove, 'families'>): readonly WeaponFamily[] => (m.families === 'any' ? WEAPON_FAMILIES : m.families);

/** The move class `classId` plays with a weapon of `family` (null: bare hands); null when the class has no row. */
export function resolveMove(motion: Moves | null, classId: string, family: WeaponFamily | null): ResolvedMove | null {
  const row = own(motion?.attackMoves, classId);
  if (!row) return null;
  const listed = Object.entries(row.moves).find(([, m]) => moveFamilies(m).includes(family ?? 'claw'));
  const base = { group: row.fallbackGroup, rest: row.rest, overlay: family !== null };
  if (listed) {
    const [id, move] = listed;
    return { ...base, id, move, fallback: false, groupOnly: false, projectile: family === null ? null : move.projectile ?? null };
  }
  return { ...base, id: row.fallback, move: row.moves[row.fallback], fallback: true, groupOnly: true, projectile: null };
}

/** Pass RW (docs/REMIX_GEAR_PLAN.md 14): the piece a hero shows in its weapon hand. Remix off-hand pieces with a
 *  `family` (an instrument, a tome, a fan, a tool) are what some moves are drawn for: the weapon when the class has a
 *  move for its family; else the off-hand piece when the class has a move for the piece's family; else the weapon
 *  (on the fallback move); with no weapon, the piece. A piece without a family (a shield) is never shown. */
export function shownPiece<T extends { type: string; family?: WeaponFamily }>(motion: Moves | null, classId: string,
  weapon: T | null, off: T | null): T | null {
  const piece = off && off.type !== 'weapon' && off.family ? off : null;
  if (!piece) return weapon;
  const listed = (family: WeaponFamily | undefined): boolean => !!family && resolveMove(motion, classId, family)?.fallback === false;
  if (weapon && (listed(weapon.family) || !listed(piece.family))) return weapon;
  return { ...piece, type: 'weapon' };
}

/** Plan E13: whether a Fight by class `classId` with `weapon` and the off-hand piece `off` plays a `place: dual` move
 *  (the off hand's weapon is drawn and strikes), by the piece the hero shows (`shownPiece`), as the battle view
 *  resolves it. A class without moves, or no motion data: true, so the numbers never depend on the art. */
export function fightIsDual<T extends { type: string; family?: WeaponFamily }>(motion: Moves | null, classId: string,
  weapon: T | null, off: T | null): boolean {
  const move = resolveMove(motion, classId, shownPiece(motion, classId, weapon, off)?.family ?? null);
  return !move || move.move.place === 'dual';
}

/** The keys of move `id`: its frames are `mv_<id>_k1` .. `k<n>`, its bridges `mv_<id>_b1` .. `b<n>` (n: `moveKeyCount`). */
export function moveKeys(id: string): MoveKeys {
  return `mv_${id}`;
}

export const isMoveKeys = (keys: string): keys is MoveKeys => keys.startsWith('mv_');

/** The keys move `move` draws (pass RA-F): the highest key its sequence names, 3 at least. */
export function moveKeyCount(move: Pick<AttackMove, 'sequence'>): number {
  return Math.max(3, ...move.sequence.map((s) => s.key));
}

/** True when a sheet's frames carry every key of move `id` (`keys` of them). */
export function sheetHasMove(frames: readonly string[], id: string, keys = 3): boolean {
  for (let k = 1; k <= keys; k++) if (!frames.includes(`mv_${id}_k${k}`)) return false;
  return true;
}

/** The frames of class `cls`'s move `id` in play order (`moveFrames` with the row's key count; no row: three keys). */
export function classMoveFrames(motion: Moves | null, cls: string, id: string): string[] {
  const move = own(own(motion?.attackMoves, cls)?.moves, id);
  return moveFrames(id, move ? moveKeyCount(move) : 3);
}

/** The moves whose first three keys a sheet carries, read from its frame names (a move of more keys: `sheetHasMove`). */
export function sheetMoves(frames: Iterable<string>): Set<string> {
  const have = new Set(frames);
  const out = new Set<string>();
  for (const f of have) {
    const m = /^mv_(.+)_k1$/.exec(f);
    if (m && have.has(`mv_${m[1]}_k2`) && have.has(`mv_${m[1]}_k3`)) out.add(m[1]);
  }
  return out;
}

/** The sequence step (1-based) the action resolves in: the step the first effect names; for an `arrival` effect the
 *  step its projectile leaves on (the action then resolves when it arrives, `resolvesOnArrival`). */
export function hitStep(move: AttackMove): number {
  const s = move.effects[0]?.step;
  const n = s === 'arrival' ? move.projectile?.fromStep : s;
  return Math.max(1, Math.min(move.sequence.length, n ?? move.sequence.length));
}

/** Pass RA-F: the step (1-based) the action is presented on: the move's `resolve`, else the step it resolves in. The
 *  action is computed as `hitStep` starts, so each effect is drawn on its own step; the number, the result line and
 *  the enemy's reaction wait for this one. */
export function resolveStep(move: AttackMove): number {
  const h = hitStep(move);
  return Math.max(h, Math.min(move.sequence.length, move.resolve ?? h));
}

/** Plan 5.1 "Ranged" (D-RX41's row rule; nothing reads it yet): a move in place with a projectile is a ranged attack. */
export function isRanged(move: AttackMove): boolean {
  return move.path === 'place' && move.projectile !== undefined;
}

/** True when the action resolves as the move's projectile arrives (its first effect is on `arrival`). */
export function resolvesOnArrival(move: AttackMove): boolean {
  return move.effects[0]?.step === 'arrival' && move.projectile !== undefined;
}

/** The families class `cls` uses in Remix (`classFamilies`; the literal `any`: every family), or undefined (no row). */
export function classFamiliesOf(motion: Pick<WeaponMotionData, 'classFamilies'> | null, cls: string): WeaponFamily[] | undefined {
  const row = own(motion?.classFamilies, cls);
  return row === 'any' ? [...WEAPON_FAMILIES] : row;
}

/** A family's default hold group (weapon-motion.yaml `holdGroups`), or undefined. */
export function holdGroupOf(motion: Pick<WeaponMotionData, 'holdGroups'> | null, family: WeaponFamily): HoldGroup | undefined {
  const groups = motion?.holdGroups ?? {};
  return (Object.keys(groups) as HoldGroup[]).find((g) => groups[g]?.includes(family));
}
