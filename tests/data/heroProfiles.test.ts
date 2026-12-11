/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.3): the class x profile matrix, every weapon's family, and the fallback chain.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { classProfiles, resolveProfile, sheetProfiles } from '../../src/data/heroProfiles.js';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import { WEAPON_FAMILIES, type DrawnProfile } from '../../src/types/weapons.js';
import type { CharacterClassData, ItemData } from '../../src/types/index.js';

const read = (p: string): unknown => parse(readFileSync(p, 'utf-8'));
const items = read('assets/data/items.yaml') as ItemData[];
const classes = read('assets/data/classes.yaml') as CharacterClassData[];
const motion = validateWeaponMotion(read('assets/data/weapon-motion.yaml'));
const matrix = classProfiles(items, classes, motion);

/** The classic 12's drawn profiles (plan 2.3), pinned: a new weapon that reaches a new profile fails here first. */
const CLASSIC: Record<string, DrawnProfile[]> = {
  warrior: ['slash', 'heavy', 'thrust', 'punch'], knight: ['slash', 'heavy', 'thrust', 'punch'],
  thief: ['slash', 'thrust', 'punch'], ninja: ['slash', 'heavy', 'thrust', 'flail', 'punch'],
  monk: ['slash', 'flail', 'punch'], master: ['slash', 'flail', 'punch'],
  white_mage: ['slash', 'heavy', 'punch'], white_wizard: ['slash', 'heavy', 'punch'],
  black_mage: ['slash', 'thrust', 'punch'], black_wizard: ['slash', 'thrust', 'punch'],
  red_mage: ['slash', 'heavy', 'thrust', 'punch'], red_wizard: ['slash', 'heavy', 'thrust', 'punch'],
};

describe('pass HW: weapon families and motion profiles', () => {
  it('every weapon has a family', () => {
    const missing = items.filter((i) => i.type === 'weapon' && !(WEAPON_FAMILIES as readonly string[]).includes(i.family ?? ''));
    expect(missing.map((i) => i.id)).toEqual([]);
  });

  it('no non-weapon has a family', () => {
    expect(items.filter((i) => i.type !== 'weapon' && i.family !== undefined).map((i) => i.id)).toEqual([]);
  });

  it('every class in weapon-motion.yaml exists and every preview weapon is one it can equip', () => {
    for (const [id, c] of Object.entries(motion.classes)) {
      const cls = classes.find((x) => x.id === id);
      expect(cls, id).toBeDefined();
      if (!c.preview) continue;
      const w = items.find((i) => i.id === c.preview);
      expect(w?.type, `${id} preview ${c.preview}`).toBe('weapon');
      expect(w!.usableBy, `${id} preview ${c.preview}`).toContain(cls!.copyOf ?? id);
    }
  });

  it('the classic 12 draw exactly the pinned profiles', () => {
    for (const [id, drawn] of Object.entries(CLASSIC)) expect(matrix[id].drawn, id).toEqual(drawn);
  });

  it('with its drawn keys, every (class, family) pair and bare hands play the wanted profile, no fallback', () => {
    for (const c of classes) {
      const have = new Set(matrix[c.id].drawn);
      for (const f of [...matrix[c.id].families, null]) {
        const r = resolveProfile(motion, c.id, f, have);
        expect(r.fellBack, `${c.id} ${f ?? 'unarmed'}`).toBe(false);
      }
    }
  });

  it('a sheet with no profile keys (the 52 user classes until P5) always ends on the core attack key', () => {
    for (const c of classes) {
      for (const f of [...matrix[c.id].families, null]) {
        expect(resolveProfile(motion, c.id, f, new Set()).keys, `${c.id} ${f}`).toBe('attack');
      }
    }
  });

  it('the fallback chain: unarmed without punch keys plays thrust, then slash', () => {
    expect(resolveProfile(motion, 'warrior', null, new Set(['thrust', 'slash'])).keys).toBe('thrust');
    expect(resolveProfile(motion, 'white_mage', null, new Set(['slash', 'heavy'])).keys).toBe('slash');
    expect(resolveProfile(motion, 'white_mage', 'staff', new Set(['slash'])))
      .toEqual({ keys: 'slash', profile: 'bludgeon', fellBack: false });
  });

  it('class overrides (U3): the legionnaire and the fencer thrust with a sword', () => {
    for (const id of ['legionnaire', 'centurion', 'fencer', 'duelist']) {
      expect(resolveProfile(motion, id, 'sword', new Set(['slash', 'thrust'])).profile, id).toBe('thrust');
    }
    expect(resolveProfile(motion, 'warrior', 'sword', new Set(['slash', 'thrust'])).profile).toBe('slash');
  });

  it('sheetProfiles reads a profile only when all three of its frames are present', () => {
    expect([...sheetProfiles(['slash_wind', 'slash_strike', 'slash_follow', 'thrust_draw'])]).toEqual(['slash']);
  });

  it('the validator refuses a chain that does not end on attack and an unknown override', () => {
    const raw = read('assets/data/weapon-motion.yaml') as Record<string, unknown>;
    expect(() => validateWeaponMotion({ ...raw, fallback: ['punch'] })).toThrow(/fallback/);
    expect(() => validateWeaponMotion({ ...raw, classes: { x: { override: { sword: 'kick' } } } })).toThrow(/override/);
  });
});
