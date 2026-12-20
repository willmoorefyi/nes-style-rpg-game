/**
 * Validator of pass RA's parts of `assets/data/weapon-motion.yaml` (docs/REMIX_ATTACK_PLAN.md 3, 5.1):
 * `holdGroups` (every family in exactly one known group), `classFamilies` (known families, none twice) and
 * `attackMoves`. A class's moves: a known `fallback` move, `fallbackGroup`, `rest`, and per move its families, path,
 * sequence, effects, place and projectile. Refused: a family in two moves of one class; a class with both a row here
 * and a `classes.<id>.override`; a fallback move that is in place, has a projectile or uses an overlay state.
 */
import { HIT_EFFECTS, HOLD_GROUPS, WEAPON_FAMILIES } from '../types/weapons.js';
import { MOVE_ID, MOVE_PATHS, MOVE_PLACES, OVERLAY_STATES } from '../types/attackMoves.js';

type Need = (ok: boolean, msg: string) => void;
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const oneOf = (list: readonly string[], v: unknown): boolean => typeof v === 'string' && list.includes(v);
const isFamily = (v: unknown): boolean => oneOf(WEAPON_FAMILIES, v);
const isCount = (v: unknown): v is number => Number.isInteger(v) && (v as number) > 0;
const families = (v: unknown): v is string[] => Array.isArray(v) && v.length > 0 && v.every(isFamily) && new Set(v).size === v.length;
const onlyKeys = (o: Record<string, unknown>, keys: string[], at: string, need: Need): void => {
  for (const k of Object.keys(o)) need(keys.includes(k), `${at}.${k}: unknown key`);
};

/** `holdGroups`: {<group>: [families]}; every family of WEAPON_FAMILIES in exactly one group. */
export function validateHoldGroups(g: unknown, need: Need): void {
  need(isObj(g), 'holdGroups: expected an object');
  const seen = new Map<string, string>();
  for (const [name, fams] of Object.entries(g as Record<string, unknown>)) {
    need(oneOf(HOLD_GROUPS, name), `holdGroups.${name}: unknown hold group`);
    need(Array.isArray(fams) && fams.every(isFamily), `holdGroups.${name}: expected a list of families`);
    for (const f of fams as string[]) {
      need(!seen.has(f), `holdGroups.${name}: ${f} is already in ${seen.get(f)}`);
      seen.set(f, name);
    }
  }
  for (const f of WEAPON_FAMILIES) need(seen.has(f), `holdGroups: ${f} has no default hold group`);
}

/** `classFamilies`: {<class>: [families]}, none twice. */
export function validateClassFamilies(c: unknown, need: Need): void {
  need(isObj(c), 'classFamilies: expected an object');
  for (const [id, fams] of Object.entries(c as Record<string, unknown>)) {
    need(families(fams), `classFamilies.${id}: expected a list of families, none twice`);
  }
}

/** `attackMoves`: {<class>: {fallback, fallbackGroup, rest, moves}}; `overrides`: the classes with a `classes.<id>.override`. */
export function validateAttackMoves(a: unknown, overrides: ReadonlySet<string>, need: Need): void {
  need(isObj(a), 'attackMoves: expected an object');
  for (const [cls, row] of Object.entries(a as Record<string, unknown>)) {
    const at = `attackMoves.${cls}`;
    need(!overrides.has(cls), `${at}: the class also has classes.${cls}.override; a class with moves ignores it, delete one`);
    need(isObj(row), `${at}: expected an object`);
    const r = row as Record<string, unknown>;
    onlyKeys(r, ['fallback', 'fallbackGroup', 'rest', 'moves'], at, need);
    need(isObj(r.moves) && Object.keys(r.moves).length > 0, `${at}.moves: expected at least one move`);
    const moves = r.moves as Record<string, unknown>;
    const owner = new Map<string, string>();
    for (const [id, m] of Object.entries(moves)) {
      need(MOVE_ID.test(id), `${at}.moves.${id}: a move id is lower-case letters, digits and underscores, starting with a letter (it names mv_<id>_k1)`);
      validateMove(m, `${at}.moves.${id}`, need);
      for (const f of (m as { families: string[] }).families) {
        need(!owner.has(f), `${at}.moves.${id}.families: ${f} is already played by the move ${owner.get(f)}`);
        owner.set(f, id);
      }
    }
    need(oneOf(HOLD_GROUPS, r.fallbackGroup), `${at}.fallbackGroup: expected one of ${HOLD_GROUPS.join(', ')}`);
    need(r.rest === 'shown' || r.rest === 'hidden', `${at}.rest: expected shown or hidden`);
    need(typeof r.fallback === 'string' && isObj(moves[r.fallback]), `${at}.fallback: expected the id of one of its moves`);
    const fb = moves[r.fallback as string] as Record<string, unknown>;
    need(fb.path !== 'place', `${at}.fallback: ${String(r.fallback)} is in place (path: place); the fallback is a plain melee move`);
    need(fb.projectile === undefined, `${at}.fallback: ${String(r.fallback)} has a projectile; the fallback is a plain melee move`);
    need((fb.sequence as Record<string, unknown>[]).every((s) => s.overlay === undefined || s.overlay === 'shown'),
      `${at}.fallback: ${String(r.fallback)} uses an overlay state; the fallback is a plain melee move`);
  }
}

function validateMove(m: unknown, at: string, need: Need): void {
  need(isObj(m), `${at}: expected an object`);
  const mm = m as Record<string, unknown>;
  onlyKeys(mm, ['families', 'path', 'sequence', 'effects', 'place', 'projectile'], at, need);
  need(families(mm.families), `${at}.families: expected a list of families, none twice`);
  need(oneOf(MOVE_PATHS, mm.path), `${at}.path: expected one of ${MOVE_PATHS.join(', ')}`);
  need(oneOf(MOVE_PLACES, mm.place), `${at}.place: expected one of ${MOVE_PLACES.join(', ')}`);
  need(Array.isArray(mm.sequence) && mm.sequence.length > 0, `${at}.sequence: expected a list of steps`);
  const steps = mm.sequence as unknown[];
  steps.forEach((s, i) => {
    const sat = `${at}.sequence[${i}]`;
    need(isObj(s), `${sat}: expected {key, frames, hold?, overlay?}`);
    const ss = s as Record<string, unknown>;
    onlyKeys(ss, ['key', 'frames', 'hold', 'overlay'], sat, need);
    need(ss.key === 1 || ss.key === 2 || ss.key === 3, `${sat}.key: expected 1, 2 or 3`);
    need(isCount(ss.frames), `${sat}.frames: expected a positive integer`);
    if (ss.hold !== undefined) need(typeof ss.hold === 'boolean', `${sat}.hold: expected a boolean`);
    if (ss.overlay !== undefined) need(oneOf(OVERLAY_STATES, ss.overlay), `${sat}.overlay: expected one of ${OVERLAY_STATES.join(', ')}`);
  });
  const isStep = (v: unknown): boolean => isCount(v) && v <= steps.length;
  if (mm.projectile !== undefined) {
    need(isObj(mm.projectile), `${at}.projectile: expected {sprite, fromStep, returns?, tether?}`);
    const p = mm.projectile as Record<string, unknown>;
    onlyKeys(p, ['sprite', 'fromStep', 'returns', 'tether'], `${at}.projectile`, need);
    need(typeof p.sprite === 'string' && p.sprite.length > 0, `${at}.projectile.sprite: expected a sprite name`);
    need(isStep(p.fromStep), `${at}.projectile.fromStep: expected a step of the sequence (1 to ${steps.length})`);
    for (const k of ['returns', 'tether']) if (p[k] !== undefined) need(typeof p[k] === 'boolean', `${at}.projectile.${k}: expected a boolean`);
  }
  need(Array.isArray(mm.effects) && mm.effects.length > 0, `${at}.effects: expected at least one {step, effect}`);
  (mm.effects as unknown[]).forEach((e, i) => {
    const eat = `${at}.effects[${i}]`;
    need(isObj(e), `${eat}: expected {step, effect}`);
    const ee = e as Record<string, unknown>;
    onlyKeys(ee, ['step', 'effect'], eat, need);
    need(oneOf(HIT_EFFECTS, ee.effect), `${eat}.effect: expected one of ${HIT_EFFECTS.join(', ')}`);
    if (ee.step === 'arrival') need(mm.projectile !== undefined, `${eat}.step: arrival needs a projectile`);
    else need(isStep(ee.step), `${eat}.step: expected a step of the sequence (1 to ${steps.length}) or arrival`);
  });
}
