/**
 * Validator of `assets/data/weapon-motion.yaml` (pass HW, docs/HERO_WEAPON_PLAN.md 2.3): every family has a known
 * profile or an ordered list of them (D-HW43), every profile its motion, the fallback chain ends on `attack`, class overrides name known families and
 * profiles; the idle hold (D-HW34) names known families, frame names, an angle and per-class numbers; the midpoint
 * grip (D-HW37) names known families and fractions; the weapon hands (D-HW38) in schemaValidationWeaponHands.ts; the
 * carry grip (D-HW39, the hammer carry) names known families, weapon-hands animations, a near-head fraction and angles;
 * the two-stick nunchaku (D-HW45) in schemaValidationTwoStick.ts; pass RA's hold groups, class families and attack
 * moves in schemaValidationAttackMoves.ts.
 */
import { ValidationError } from './schemaValidation.js';
import { HIT_EFFECTS, MOTION_PROFILES, WEAPON_FAMILIES, type WeaponMotionData } from '../types/weapons.js';
import { validateWeaponHands } from './schemaValidationWeaponHands.js';
import { validateTwoStick } from './schemaValidationTwoStick.js';
import { validateCycles } from './schemaValidationCycles.js';
import { validateAttackMoves, validateClassFamilies, validateHoldGroups, validateProjectiles } from './schemaValidationAttackMoves.js';

const EFFECTS: readonly string[] = HIT_EFFECTS;
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const isProfile = (v: unknown): boolean => (MOTION_PROFILES as readonly unknown[]).includes(v);
/** D-HW43: one profile, or a non-empty ordered list of known profiles, none twice. */
const isProfileList = (v: unknown): boolean => (Array.isArray(v)
  ? v.length > 0 && v.every(isProfile) && new Set(v).size === v.length : isProfile(v));
const isFamily = (v: unknown): boolean => (WEAPON_FAMILIES as readonly unknown[]).includes(v);

function need(ok: boolean, msg: string): void {
  if (!ok) throw new ValidationError(`weapon-motion: ${msg}`);
}

export function validateWeaponMotion(data: unknown): WeaponMotionData {
  need(isObj(data), 'expected an object');
  const d = data as Record<string, unknown>;
  need(isObj(d.families), 'families: expected an object');
  for (const f of WEAPON_FAMILIES) {
    need(isProfileList((d.families as Record<string, unknown>)[f]), `families.${f}: expected a profile or a list of profiles, none twice`);
  }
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
        need(isFamily(f) && isProfileList(p), `classes.${id}.override.${f}: expected a family -> profile or list of profiles`);
      }
    }
    if (cc.preview !== undefined) need(typeof cc.preview === 'string', `classes.${id}.preview: expected a weapon id`);
  }
  // D-HW38: the weapon hands first, so a hold's `animations` and a staff angle's `<frame>@<animation>` key are checked
  // against its animations.
  const anims = d.weaponHands !== undefined ? validateWeaponHands(d.weaponHands).animations : {};
  if (d.idleHold !== undefined) validateIdleHold(d.idleHold, anims);
  if (d.groundRule !== undefined) validateGroundRule(d.groundRule);
  // S11: a staff angle on a frame the staff is planted on would never show, so the planted frames are passed in.
  if (d.midGrip !== undefined) validateMidGrip(d.midGrip, stavesPlanted(d.idleHold, d.midGrip), anims);
  if (d.carryGrip !== undefined) validateCarryGrip(d.carryGrip, anims, d.midGrip);
  if (d.twoStick !== undefined) validateTwoStick(d.twoStick, need);
  if (d.cycles !== undefined) validateCycles(d.cycles, need);
  // pass RA (docs/REMIX_ATTACK_PLAN.md 3, 5.1): hold groups, class families and attack moves
  if (d.holdGroups !== undefined) validateHoldGroups(d.holdGroups, need);
  if (d.classFamilies !== undefined) validateClassFamilies(d.classFamilies, need);
  const overrides = new Set(Object.entries(d.classes as Record<string, { override?: unknown }>).flatMap(([id, c]) => (c.override !== undefined ? [id] : [])));
  const sprites = validateProjectiles(d.projectiles, need);
  if (d.attackMoves !== undefined) validateAttackMoves(d.attackMoves, overrides, sprites, need);
  return data as WeaponMotionData;
}

/** The frames on which a weapon of a midGrip family is planted by an idleHold hold for every class (no forClasses). */
function stavesPlanted(hold: unknown, mid: unknown): Set<string> {
  const out = new Set<string>();
  const fams = isObj(mid) && Array.isArray(mid.families) ? mid.families : [];
  const holds = isObj(hold) && Array.isArray(hold.holds) ? hold.holds : [];
  for (const s of holds) {
    if (!isObj(s) || s.forClasses !== undefined || !Array.isArray(s.families) || !Array.isArray(s.frames)) continue;
    if (s.families.some((f) => fams.includes(f))) for (const f of s.frames) if (typeof f === 'string') out.add(f);
  }
  return out;
}

const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);

/** A hold angle: the axis must be slid down to the ground, so (0, 180) open (D-HW35; 90 = upright). */
const isHoldAngle = (v: unknown): boolean => isNum(v) && v > 0 && v < 180;

/** `idleHold` (D-HW34): holds (D-HW36: a list of {families, frames, angle?, minHead?, forClasses?}, no (family, frame) pair twice), an
 *  angle in (0, 180), minHead >= 0, classes of {dx?, angle?, fist?, z?, frames?: {<frame>: {dx?, angle?, fist?, z?}}}
 *  (D-HW35), each frame override naming a frame of some hold. */
function validateIdleHold(h: unknown, anims: Readonly<Record<string, string[]>>): void {
  need(isObj(h), 'idleHold: expected an object');
  const hh = h as Record<string, unknown>;
  need(Array.isArray(hh.holds) && hh.holds.length > 0, 'idleHold.holds: expected a list of holds');
  const frames = new Set<string>();
  const pairs = new Set<string>();
  (hh.holds as unknown[]).forEach((s, i) => {
    const at = `idleHold.holds[${i}]`;
    need(isObj(s), `${at}: expected an object`);
    const ss = s as Record<string, unknown>;
    for (const k of Object.keys(ss)) need(['families', 'frames', 'angle', 'minHead', 'forClasses', 'animations'].includes(k), `${at}.${k}: unknown key`);
    need(Array.isArray(ss.families) && ss.families.length > 0 && ss.families.every(isFamily), `${at}.families: expected known families`);
    need(Array.isArray(ss.frames) && ss.frames.length > 0 && ss.frames.every((f) => typeof f === 'string'),
      `${at}.frames: expected frame names`);
    if (ss.forClasses !== undefined) {
      need(Array.isArray(ss.forClasses) && ss.forClasses.length > 0 && ss.forClasses.every((c) => typeof c === 'string'),
        `${at}.forClasses: expected class ids`);
    }
    if (ss.animations !== undefined) {
      // D-HW38 ruling 2: the animations it holds in (weaponHands.animations)
      need(Array.isArray(ss.animations) && ss.animations.length > 0
        && ss.animations.every((a) => typeof a === 'string' && Array.isArray(anims[a])), `${at}.animations: expected weaponHands animations`);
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

/** A midpoint-grip fraction: the head art must stay beyond the hand and the foot below it, so [0.1, 0.9].
 *  Rule S9 (hw-weapons-v2): the hand stays near the middle, so [0.4, 0.6]. */
const isFraction = (v: unknown): boolean => isNum(v) && v >= 0.4 && v <= 0.6;

/** A staff angle (rule S11): degrees in [0, 360), a whole number of 11.25-degree steps (the art has 32 angles). */
const isGridAngle = (v: unknown): boolean => isNum(v) && v >= 0 && v < 360 && Number.isInteger(v / 11.25);

/** `midGrip` (D-HW37): known families, a fraction in [0.1, 0.9], classes of {fraction?, frames?: {<frame>: {fraction?,
 *  flip?}}}.
 *  Rules S9-S11 (hw-weapons-v2): the fractions in [0.4, 0.6] (the hand at one place on the staff, the midpoint unless a
 *  class states a visual reason), no per-frame `frames` (fraction, flip: the staff slid through the hand and turned end
 *  for end), and per class `angles`: {<frame>: degrees on the 32-angle grid}, never on a planted hold frame. */
function validateMidGrip(m: unknown, planted: ReadonlySet<string>, anims: Readonly<Record<string, string[]>>): void {
  need(isObj(m), 'midGrip: expected an object');
  const mm = m as Record<string, unknown>;
  for (const k of Object.keys(mm)) need(['families', 'fraction', 'classes'].includes(k), `midGrip.${k}: unknown key`);
  need(Array.isArray(mm.families) && mm.families.length > 0 && mm.families.every(isFamily), 'midGrip.families: expected known families');
  need(isFraction(mm.fraction), 'midGrip.fraction: expected a number in [0.4, 0.6] (rule S9)');
  if (mm.classes === undefined) return;
  need(isObj(mm.classes), 'midGrip.classes: expected an object');
  for (const [id, c] of Object.entries(mm.classes as Record<string, unknown>)) {
    const at = `midGrip.classes.${id}`;
    need(isObj(c), `${at}: expected an object`);
    const cc = c as Record<string, unknown>;
    // S9 / S10: the per-frame fraction and the flip are refused by name, so an old entry says why it is wrong.
    need(cc.frames === undefined, `${at}.frames: per-frame fraction and flip are retired (rules S9, S10); give the staff's angle in ${at}.angles`);
    for (const k of Object.keys(cc)) need(['fraction', 'angles'].includes(k), `${at}.${k}: unknown key`);
    if (cc.fraction !== undefined) need(isFraction(cc.fraction), `${at}.fraction: expected a number in [0.4, 0.6] (rule S9)`);
    if (cc.angles === undefined) continue;
    need(isObj(cc.angles), `${at}.angles: expected an object`);
    for (const [name, a] of Object.entries(cc.angles as Record<string, unknown>)) {
      need(isGridAngle(a), `${at}.angles.${name}: expected degrees in [0, 360) on the 32-angle grid (11.25 a step)`);
      need(!planted.has(name), `${at}.angles.${name}: a planted hold frame (idleHold) keeps its hold`);
      if (name.includes('@')) {
        // D-HW38: `<frame>@<animation>`, the frame's angle inside that animation only (READY inside the walk)
        const [frame, anim] = name.split('@');
        need(!!anims[anim]?.includes(frame), `${at}.angles.${name}: expected <frame>@<animation> of weaponHands.animations`);
      }
    }
  }
}

/** `carryGrip` (D-HW39): known families (none of the midGrip's: one slide per weapon; HW-F, ruling R23: the list may
 *  be empty, the carry is retired and a hammer is held by its `haft` hold row), animations of weaponHands, a
 *  fraction in [0.7, 0.9] (the hand just below the head), per class `angles` keyed by a frame of those animations or
 *  `<frame>@<animation>`, on the 32-angle grid. */
function validateCarryGrip(c: unknown, anims: Readonly<Record<string, string[]>>, mid: unknown): void {
  need(isObj(c), 'carryGrip: expected an object');
  const cc = c as Record<string, unknown>;
  for (const k of Object.keys(cc)) need(['families', 'animations', 'fraction', 'classes'].includes(k), `carryGrip.${k}: unknown key`);
  const midFams = isObj(mid) && Array.isArray(mid.families) ? mid.families : [];
  need(Array.isArray(cc.families) && cc.families.every((f) => isFamily(f) && !midFams.includes(f)),
    'carryGrip.families: expected known families not held at the midpoint (midGrip)');
  need(Array.isArray(cc.animations) && cc.animations.length > 0 && cc.animations.every((a) => typeof a === 'string' && !!anims[a]),
    'carryGrip.animations: expected animations of weaponHands.animations');
  need(isNum(cc.fraction) && cc.fraction >= 0.7 && cc.fraction <= 0.9, 'carryGrip.fraction: expected a number in [0.7, 0.9]');
  if (cc.classes === undefined) return;
  need(isObj(cc.classes), 'carryGrip.classes: expected an object');
  const frames = new Set((cc.animations as string[]).flatMap((a) => anims[a]));
  for (const [id, k] of Object.entries(cc.classes as Record<string, unknown>)) {
    const at = `carryGrip.classes.${id}`;
    need(isObj(k) && Object.keys(k).every((x) => x === 'angles'), `${at}: expected {angles}`);
    const angles = (k as Record<string, unknown>).angles;
    if (angles === undefined) continue;
    need(isObj(angles), `${at}.angles: expected an object`);
    for (const [name, a] of Object.entries(angles as Record<string, unknown>)) {
      need(isGridAngle(a), `${at}.angles.${name}: expected degrees in [0, 360) on the 32-angle grid (11.25 a step)`);
      const [frame, anim] = name.split('@');
      need(anim === undefined ? frames.has(frame) : (cc.animations as string[]).includes(anim) && !!anims[anim]?.includes(frame),
        `${at}.angles.${name}: expected a frame (or <frame>@<animation>) of the carry animations`);
    }
  }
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
