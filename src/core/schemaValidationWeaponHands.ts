/**
 * Validator of `weapon-motion.yaml` `weaponHands` (pass HW, docs/HERO_WEAPON_PLAN.md D-HW38, the weapon hand rules):
 * every animation lists its hero frames; every class's animation names a known animation, one `weaponHand` (lead or
 * rear) and that hand's `layer`; a frame override names a frame of its animation and only `at`, `angle`, `z`,
 * `inferred` (H7: an inferred point is always behind the body); `hiddenStaff` gives each hidden frame a reason.
 * Pass RA: a class may name a move's animation, `attack_mv_<id>`, whose frames are the move's six (attackMoves.ts).
 * Pass RA E7: within an animation the weapon stays in one hand, but a class with a `dual` move (`dual`, from the
 * raw `attackMoves`) may name the second weapon's hand, `offHand` (the other hand).
 * H8 (hw-weapons-v4): the layer is derived from the weapon hand (lead: back, rear: front), so an animation states no
 * `layer`; a frame's `z` is an exception only: it differs from the hand's layer and carries its `why`.
 */
import { ValidationError } from './schemaValidation.js';
import type { WeaponHandsData } from '../types/weaponHands.js';
import { MOVE_ANIM, MOVE_KEYS_MAX, moveFrames } from '../types/attackMoves.js';

const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);
const isZ = (v: unknown): boolean => v === 'front' || v === 'back';

function need(ok: boolean, msg: string): void {
  if (!ok) throw new ValidationError(`weapon-motion: weaponHands.${msg}`);
}

export function validateWeaponHands(data: unknown, dual: ReadonlySet<string> = new Set()): WeaponHandsData {
  need(isObj(data), ' expected an object');
  const d = data as Record<string, unknown>;
  for (const k of Object.keys(d)) need(['animations', 'classes', 'hiddenStaff'].includes(k), `${k}: unknown key`);
  need(isObj(d.animations) && Object.keys(d.animations).length > 0, 'animations: expected an object of frame lists');
  const anims = d.animations as Record<string, unknown>;
  for (const [a, fr] of Object.entries(anims)) {
    need(Array.isArray(fr) && fr.length > 0 && fr.every((f) => typeof f === 'string' && f.length > 0),
      `animations.${a}: expected a list of frame names`);
    need(new Set(fr as string[]).size === (fr as string[]).length, `animations.${a}: a frame is listed twice`);
    need(!MOVE_ANIM.test(a), `animations.${a}: a move's animation is not listed (its frames are mv_<id>_b1, k1, then each later key and its bridge: k2, b2, k3, b3 ...)`);
  }
  need(isObj(d.classes), 'classes: expected an object');
  for (const [cls, c] of Object.entries(d.classes as Record<string, unknown>)) {
    need(isObj(c) && Object.keys(c).length > 0, `classes.${cls}: expected an object of animations`);
    // pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): a move's animation `attack_mv_<id>` is not listed: its frames are the move's
    for (const [a, v] of Object.entries(c as Record<string, unknown>)) {
      const mv = MOVE_ANIM.exec(a);
      validateAnimation(`classes.${cls}.${a}`, v, anims[a] ?? (mv ? moveFrames(mv[1], MOVE_KEYS_MAX) : undefined), dual.has(cls));
    }
  }
  if (d.hiddenStaff !== undefined) {
    need(isObj(d.hiddenStaff), 'hiddenStaff: expected an object');
    for (const [cls, fr] of Object.entries(d.hiddenStaff as Record<string, unknown>)) {
      need(isObj(fr), `hiddenStaff.${cls}: expected frame -> reason`);
      for (const [f, why] of Object.entries(fr as Record<string, unknown>)) {
        need(typeof why === 'string' && why.trim().length > 0, `hiddenStaff.${cls}.${f}: expected the reason`);
      }
    }
  }
  return data as WeaponHandsData;
}

/** One class animation: {weaponHand: lead | rear, frames?: {<frame of the animation>: override}}. H8 (hw-weapons-v4):
 *  no `layer` (it is the weapon hand's: lead back, rear front). */
function validateAnimation(at: string, v: unknown, frames: unknown, dual: boolean): void {
  need(Array.isArray(frames), `${at}: not an animation of weaponHands.animations`);
  need(isObj(v), `${at}: expected an object`);
  const vv = v as Record<string, unknown>;
  need(vv.layer === undefined, `${at}.layer: retired (H8): the layer is the weapon hand's (lead: back, rear: front); `
    + 'a frame that differs names its own z with its why');
  for (const k of Object.keys(vv)) need(['weaponHand', 'offHand', 'frames'].includes(k), `${at}.${k}: unknown key`);
  need(vv.weaponHand === 'lead' || vv.weaponHand === 'rear', `${at}.weaponHand: expected lead or rear`);
  // pass RA E7: one hand per animation, but a class whose moves are `dual` holds a second weapon in the other hand
  if (vv.offHand !== undefined) {
    need(dual, `${at}.offHand: only a class with a dual move holds a weapon in its second hand`);
    need((vv.offHand === 'lead' || vv.offHand === 'rear') && vv.offHand !== vv.weaponHand, `${at}.offHand: expected the other hand than weaponHand`);
  }
  if (vv.frames === undefined) return;
  need(isObj(vv.frames), `${at}.frames: expected an object`);
  const layer = vv.weaponHand === 'lead' ? 'back' : 'front';
  for (const [f, o] of Object.entries(vv.frames as Record<string, unknown>)) {
    need((frames as string[]).includes(f), `${at}.frames.${f}: not a frame of the animation`);
    validateOverride(`${at}.frames.${f}`, o, layer);
  }
}

/** A frame override: at [x, y], angle (degrees in [0, 360)), z (H8: only as an exception to the weapon hand's layer,
 *  with its `why`), inferred (true, with `at`, never `front`). */
function validateOverride(at: string, o: unknown, layer: 'front' | 'back'): void {
  need(isObj(o) && Object.keys(o).length > 0, `${at}: expected at, angle, z or inferred`);
  const oo = o as Record<string, unknown>;
  for (const k of Object.keys(oo)) need(['at', 'angle', 'z', 'why', 'inferred'].includes(k), `${at}.${k}: unknown key`);
  if (oo.at !== undefined) need(Array.isArray(oo.at) && oo.at.length === 2 && oo.at.every(isNum), `${at}.at: expected [x, y]`);
  if (oo.angle !== undefined) need(isNum(oo.angle) && oo.angle >= 0 && oo.angle < 360, `${at}.angle: expected degrees in [0, 360)`);
  if (oo.z !== undefined) {
    need(isZ(oo.z), `${at}.z: expected front or back`);
    need(oo.z !== layer, `${at}.z: ${String(oo.z)} is already the weapon hand's layer (H8): drop it`);
    need(typeof oo.why === 'string' && oo.why.trim().length > 0, `${at}.why: an exception to the hand's layer says why`);
  }
  need(oo.why === undefined || oo.z !== undefined, `${at}.why: only a layer exception (z) carries a why`);
  if (oo.inferred !== undefined) {
    need(oo.inferred === true, `${at}.inferred: expected true`);
    need(oo.at !== undefined, `${at}.inferred: an inferred grip names its inferred point (at)`);
    need(oo.z !== 'front', `${at}.inferred: a hidden hand is behind the body (z back)`);
  }
}
