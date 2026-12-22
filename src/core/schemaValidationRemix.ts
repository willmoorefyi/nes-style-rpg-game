/**
 * Pass RA's sections of `assets/data/weapon-motion.yaml` in one call (docs/REMIX_ATTACK_PLAN.md 3, 5.1, 5.2), so
 * schemaValidationWeaponMotion.ts stays under its line guideline: `holdGroups`, `classFamilies`, `projectiles`,
 * `attackMoves` (schemaValidationAttackMoves.ts), and RA3's `places` (the float bob, the dual effects' offset) and
 * the chain weapons' cross-check: a family drawn as handle, chain and head (`twoStick.families`) or coiled
 * (`twoStick.coiled`) is of the `nunchaku` hold group, and in one of the two lists only.
 */
import { validateSharedRod } from './schemaValidationSharedRod.js';
import { validateAttackMoves, validateClassFamilies, validateHoldGroups, validateProjectiles } from './schemaValidationAttackMoves.js';

type Need = (ok: boolean, msg: string) => void;
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);

/** The classes with a `dual` move (read leniently from the raw data: the hands validator runs before the moves'). */
export function dualClassesOf(attackMoves: unknown): Set<string> {
  const out = new Set<string>();
  if (!isObj(attackMoves)) return out;
  for (const [cls, row] of Object.entries(attackMoves)) {
    const moves = isObj(row) && isObj(row.moves) ? Object.values(row.moves) : [];
    if (moves.some((m) => isObj(m) && m.place === 'dual')) out.add(cls);
  }
  return out;
}

/** `places`: {float: {bob: {amplitude >= 0 native px, period >= 1 frames}}, dual: {effectOffset: [x, y] screen px}}. */
export function validatePlaces(p: unknown, need: Need): void {
  need(isObj(p), 'places: expected an object');
  const pp = p as Record<string, unknown>;
  for (const k of Object.keys(pp)) need(k === 'float' || k === 'dual', `places.${k}: unknown key`);
  const bob = isObj(pp.float) ? pp.float.bob : undefined;
  need(isObj(bob) && isNum(bob.amplitude) && bob.amplitude >= 0 && Number.isInteger(bob.period) && (bob.period as number) >= 1,
    'places.float: expected {bob: {amplitude >= 0, period: whole frames >= 1}}');
  const off = isObj(pp.dual) ? pp.dual.effectOffset : undefined;
  need(Array.isArray(off) && off.length === 2 && off.every(isNum), 'places.dual: expected {effectOffset: [x, y]}');
}

export function validateRemix(d: Record<string, unknown>, need: Need): void {
  if (d.holdGroups !== undefined) validateHoldGroups(d.holdGroups, need);
  if (d.classFamilies !== undefined) validateClassFamilies(d.classFamilies, need);
  const overrides = new Set(Object.entries(d.classes as Record<string, { override?: unknown }>).flatMap(([id, c]) => (c.override !== undefined ? [id] : [])));
  const sprites = validateProjectiles(d.projectiles, need);
  if (d.attackMoves !== undefined) validateAttackMoves(d.attackMoves, overrides, sprites, need);
  if (d.places !== undefined) validatePlaces(d.places, need);
  if (d.sharedRod !== undefined) {
    validateSharedRod(d.sharedRod, d.holdGroups as Record<string, string[]> | undefined,
      (d.weaponHands as { animations?: Record<string, unknown> } | undefined)?.animations, need);
  }
  const two = d.twoStick as { families?: string[]; coiled?: string[] } | undefined;
  const chain = (d.holdGroups as Record<string, string[]> | undefined)?.nunchaku;
  if (!two || !chain) return;
  for (const f of [...(two.families ?? []), ...(two.coiled ?? [])]) need(chain.includes(f), `twoStick: ${f} is not of the nunchaku hold group`);
  for (const f of two.coiled ?? []) need(!two.families?.includes(f), `twoStick.coiled: ${f} is also in twoStick.families`);
}
