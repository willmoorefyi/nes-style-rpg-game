/**
 * Validator of `assets/data/weapon-motion.yaml` (pass HW, docs/HERO_WEAPON_PLAN.md 2.3): every family has a known
 * profile, every profile its motion, the fallback chain ends on `attack`, class overrides name known families and
 * profiles.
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
  return data as WeaponMotionData;
}
