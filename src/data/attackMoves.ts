/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): which move a class plays for a weapon, pure. A class with an
 * `attackMoves` row (weapon-motion.yaml) plays the move whose `families` lists the equipped weapon's family; a family
 * in no move plays the class's `fallback` move with the grips of its `fallbackGroup`; bare hands play the move that
 * lists `claw`, else the fallback move with no weapon drawn. A class without a row (the classic 12) resolves to null
 * and keeps the family-to-profile map, the random path and the one slash (src/data/heroProfiles.ts).
 * A row is the class's own: it is not read through `copyOf` (a move's keys are drawn on the class's own sheet).
 */
import type { AttackMove, MoveProjectile } from '../types/attackMoves.js';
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

/** The keys of move `id`: its frames are `mv_<id>_k1` .. `k3`, its bridges `mv_<id>_b1` .. `b3`. */
export function moveKeys(id: string): MoveKeys {
  return `mv_${id}`;
}

export const isMoveKeys = (keys: string): keys is MoveKeys => keys.startsWith('mv_');

/** The moves whose three keys a sheet carries, read from its frame names. */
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
