/**
 * Validator of `assets/data/weapon-motion.yaml` (pass HW, docs/HERO_WEAPON_PLAN.md 2.3): every family has a known
 * profile, every profile its motion, the fallback chain ends on `attack`, class overrides name known families and
 * profiles; the idle hold (D-HW34) names known families, frame names, an angle and per-class numbers.
 */
import { ValidationError } from './schemaValidation.js';
import { MOTION_PROFILES, WEAPON_FAMILIES, type WeaponMotionData } from '../types/weapons.js';

const EFFECTS = ['slash', 'impact', 'stab', 'blunt', 'whip', 'punch', 'claw', 'arrow', 'shot'];
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const isProfile = (v: unknown): boolean => (MOTION_PROFILES as readonly unknown[]).includes(v);
const isFamily = (v: unknown): boolean => (WEAPON_FAMILIES as readonly unknown[]).includes(v);

function need(ok: boolean, msg: string): void {
  if (!ok) throw new ValidationError(`weapon-motion: ${msg}`);
}

export function validateWeaponMotion(data: unknown): WeaponMotionData {
  need(isObj(data), 'expected an object');
  const d = data as Record<string, unknown>;
  need(isObj(d.families), 'families: expected an object');
  for (const f of WEAPON_FAMILIES) need(isProfile((d.families as Record<string, unknown>)[f]), `families.${f}: expected a profile`);
  for (const f of Object.keys(d.families as object)) need(isFamily(f), `families.${f}: unknown family`);
  need(isObj(d.profiles), 'profiles: expected an object');
  for (const p of MOTION_PROFILES) {
    const m = (d.profiles as Record<string, unknown>)[p];
    need(isObj(m), `profiles.${p}: expected an object`);
    const mm = m as Record<string, unknown>;
    need(typeof mm.advance === 'boolean', `profiles.${p}.advance: expected a boolean`);
    need(Array.isArray(mm.frames) && mm.frames.length === 3 && mm.frames.every((n) => Number.isInteger(n) && n > 0),
      `profiles.${p}.frames: expected three positive integers`);
    need(EFFECTS.includes(mm.effect as string), `profiles.${p}.effect: expected one of ${EFFECTS.join(', ')}`);
  }
  need(isProfile(d.unarmed), 'unarmed: expected a profile');
  need(Array.isArray(d.fallback) && d.fallback.length > 0 && d.fallback[d.fallback.length - 1] === 'attack'
    && d.fallback.slice(0, -1).every(isProfile), 'fallback: expected profiles ending on attack');
  need(isObj(d.classes), 'classes: expected an object');
  for (const [id, c] of Object.entries(d.classes as Record<string, unknown>)) {
    need(isObj(c), `classes.${id}: expected an object`);
    const cc = c as Record<string, unknown>;
    if (cc.override !== undefined) {
      need(isObj(cc.override), `classes.${id}.override: expected an object`);
      for (const [f, p] of Object.entries(cc.override as Record<string, unknown>)) {
        need(isFamily(f) && isProfile(p), `classes.${id}.override.${f}: expected a family -> profile`);
      }
    }
    if (cc.preview !== undefined) need(typeof cc.preview === 'string', `classes.${id}.preview: expected a weapon id`);
  }
  if (d.idleHold !== undefined) validateIdleHold(d.idleHold);
  if (d.groundRule !== undefined) validateGroundRule(d.groundRule);
  return data as WeaponMotionData;
}

const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);

/** A hold angle: the axis must be slid down to the ground, so (0, 180) open (D-HW35; 90 = upright). */
const isHoldAngle = (v: unknown): boolean => isNum(v) && v > 0 && v < 180;

/** `idleHold` (D-HW34): holds (D-HW36: a list of {families, frames, angle?, minHead?, forClasses?}, no (family, frame) pair twice), an
 *  angle in (0, 180), minHead >= 0, classes of {dx?, angle?, fist?, z?, frames?: {<frame>: {dx?, angle?, fist?, z?}}}
 *  (D-HW35), each frame override naming a frame of some hold. */
function validateIdleHold(h: unknown): void {
  need(isObj(h), 'idleHold: expected an object');
  const hh = h as Record<string, unknown>;
  need(Array.isArray(hh.holds) && hh.holds.length > 0, 'idleHold.holds: expected a list of holds');
  const frames = new Set<string>();
  const pairs = new Set<string>();
  (hh.holds as unknown[]).forEach((s, i) => {
    const at = `idleHold.holds[${i}]`;
    need(isObj(s), `${at}: expected an object`);
    const ss = s as Record<string, unknown>;
    for (const k of Object.keys(ss)) need(['families', 'frames', 'angle', 'minHead', 'forClasses'].includes(k), `${at}.${k}: unknown key`);
    need(Array.isArray(ss.families) && ss.families.length > 0 && ss.families.every(isFamily), `${at}.families: expected known families`);
    need(Array.isArray(ss.frames) && ss.frames.length > 0 && ss.frames.every((f) => typeof f === 'string'),
      `${at}.frames: expected frame names`);
    if (ss.forClasses !== undefined) {
      need(Array.isArray(ss.forClasses) && ss.forClasses.length > 0 && ss.forClasses.every((c) => typeof c === 'string'),
        `${at}.forClasses: expected class ids`);
    }
    if (ss.angle !== undefined) need(isHoldAngle(ss.angle), `${at}.angle: expected degrees in (0, 180)`);
    if (ss.minHead !== undefined) need(isNum(ss.minHead) && ss.minHead >= 0, `${at}.minHead: expected a number >= 0`);
    for (const fam of ss.families as string[]) {
      for (const f of ss.frames as string[]) {
        need(!pairs.has(`${fam}/${f}`), `${at}: ${fam} on ${f} is already held by an earlier hold`);
        pairs.add(`${fam}/${f}`);
        frames.add(f);
      }
    }
  });
  need(isHoldAngle(hh.angle), 'idleHold.angle: expected degrees in (0, 180)');
  need(isNum(hh.minHead) && hh.minHead >= 0, 'idleHold.minHead: expected a number >= 0');
  need(isObj(hh.classes), 'idleHold.classes: expected an object');
  for (const [id, c] of Object.entries(hh.classes as Record<string, unknown>)) {
    validateOverride(c, `idleHold.classes.${id}`, true);
    const fr = (c as Record<string, unknown>).frames;
    if (fr === undefined) continue;
    need(isObj(fr), `idleHold.classes.${id}.frames: expected an object`);
    for (const [name, o] of Object.entries(fr as Record<string, unknown>)) {
      need(frames.has(name), `idleHold.classes.${id}.frames.${name}: not an idleHold frame`);
      validateOverride(o, `idleHold.classes.${id}.frames.${name}`, false);
    }
  }
}

/** `groundRule` (D-HW36): tolerance >= 0 (native px), maxTurn in (0, 90] degrees, slide >= 0 (native px). */
function validateGroundRule(r: unknown): void {
  need(isObj(r), 'groundRule: expected an object');
  const rr = r as Record<string, unknown>;
  for (const k of Object.keys(rr)) need(['tolerance', 'maxTurn', 'slide'].includes(k), `groundRule.${k}: unknown key`);
  need(isNum(rr.tolerance) && rr.tolerance >= 0, 'groundRule.tolerance: expected a number >= 0');
  need(isNum(rr.maxTurn) && rr.maxTurn > 0 && rr.maxTurn <= 90, 'groundRule.maxTurn: expected degrees in (0, 90]');
  need(isNum(rr.slide) && rr.slide >= 0, 'groundRule.slide: expected a number >= 0');
}

/** One hold override: dx, angle, fist [x, y], z; `frames` only at the class level. */
function validateOverride(o: unknown, at: string, classLevel: boolean): void {
  need(isObj(o), `${at}: expected an object`);
  const oo = o as Record<string, unknown>;
  const keys = ['dx', 'angle', 'fist', 'z', ...(classLevel ? ['frames'] : [])];
  for (const k of Object.keys(oo)) need(keys.includes(k), `${at}.${k}: unknown key`);
  if (oo.dx !== undefined) need(Number.isInteger(oo.dx), `${at}.dx: expected an integer`);
  if (oo.angle !== undefined) need(isHoldAngle(oo.angle), `${at}.angle: expected degrees in (0, 180)`);
  if (oo.fist !== undefined) {
    need(Array.isArray(oo.fist) && oo.fist.length === 2 && oo.fist.every(isNum), `${at}.fist: expected [x, y]`);
  }
  if (oo.z !== undefined) need(oo.z === 'front' || oo.z === 'back', `${at}.z: expected front or back`);
}
