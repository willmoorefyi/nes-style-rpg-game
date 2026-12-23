/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.3): the class x profile matrix, every weapon's family, and the fallback chain.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { classProfiles, profileChain, profileFor, resolveProfile, sheetProfiles } from '../../src/data/heroProfiles.js';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import { WEAPON_FAMILIES, type DrawnProfile, type WeaponMotionData } from '../../src/types/weapons.js';
import type { CharacterClassData, ItemData } from '../../src/types/index.js';

const read = (p: string): unknown => parse(readFileSync(p, 'utf-8'));
const items = read('assets/data/items.yaml') as ItemData[];
const classes = read('assets/data/classes.yaml') as CharacterClassData[];
const motion = validateWeaponMotion(read('assets/data/weapon-motion.yaml'));
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf-8')) as { sheets: Record<string, { poses?: string[] }> };
const sheets = Object.fromEntries(Object.entries(atlas.sheets).flatMap(([id, s]) => (id.endsWith('@hw') && s.poses
  ? [[id.slice(0, -3), s.poses]] : [])));
const matrix = classProfiles(items, classes, motion, sheets);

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

  it('pass RG, the chakram: thrown from the hero\'s place (no advance) on the slash keys', () => {
    expect(resolveProfile(motion, 'thief', 'chakram', new Set(['slash', 'thrust'])))
      .toEqual({ keys: 'slash', profile: 'throw', fellBack: false });
    expect(motion.profiles.throw.advance).toBe(false);
  });

  it('pass RG: the other Remix families play keys the sheets carry (no bow or gun keys are drawn: shoot on the thrust keys)', () => {
    const S = (...p: string[]) => new Set(p) as Set<DrawnProfile>;
    const r = (cls: string, fam: string, ...p: string[]) => {
      const x = resolveProfile(motion, cls, fam as typeof WEAPON_FAMILIES[number], S(...p));
      return `${x.profile}>${x.keys}${x.fellBack ? ' (fallback)' : ''}`;
    };
    expect(r('warrior', 'polearm', 'slash', 'heavy', 'thrust')).toBe('heavy>heavy');
    expect(r('thief', 'polearm', 'slash', 'thrust')).toBe('thrust>thrust');
    expect(r('white_mage', 'mace', 'slash', 'heavy')).toBe('bludgeon>slash');
    expect(r('monk', 'flail', 'slash', 'flail')).toBe('bludgeon>slash');
    expect(r('ninja', 'kusarigama', 'slash', 'thrust')).toBe('slash>slash');
    expect(r('black_wizard', 'scythe', 'slash', 'thrust')).toBe('bludgeon>slash');
    expect(r('monk', 'whip', 'slash')).toBe('lash>slash');
    for (const f of ['bow', 'crossbow', 'musket', 'pistol', 'orb']) expect(r('thief', f, 'slash', 'thrust'), f).toBe('shoot>thrust');
    expect(motion.profiles.shoot).toMatchObject({ advance: false, projectile: 'shot' });
  });

  it('class overrides (U3): the fencer pair\'s and the legionnaire pair\'s overrides went with their moves (pass RA, RA4)', () => {
    for (const id of ['legionnaire', 'centurion', 'fencer', 'duelist']) {
      expect(motion.classes[id]?.override, id).toBeUndefined();
      expect(resolveProfile(motion, id, 'sword', new Set(['slash', 'thrust'])).profile, id).toBe('slash');
    }
    expect(resolveProfile(motion, 'warrior', 'sword', new Set(['slash', 'thrust'])).profile).toBe('slash');
  });

  it('sheetProfiles reads a profile only when all three of its frames are present', () => {
    expect([...sheetProfiles(['slash_wind', 'slash_strike', 'slash_follow', 'thrust_draw'])]).toEqual(['slash']);
  });

  it('D-HW43: the staff is the one listed classic family, heavy then bludgeon; a single profile is a list of one (pass RG: seven Remix families are listed too)', () => {
    expect(motion.families.staff).toEqual(['heavy', 'bludgeon']);
    expect(profileChain(motion, 'warrior', 'staff')).toEqual(['heavy', 'bludgeon']);
    expect(profileChain(motion, 'warrior', 'sword')).toEqual(['slash']);
    expect(profileChain(motion, 'warrior', null)).toEqual([motion.unarmed]);
    expect(Object.entries(motion.families).filter(([, p]) => Array.isArray(p)).map(([f]) => f))
      .toEqual(['staff', 'bow', 'polearm', 'scythe', 'flail', 'crossbow', 'musket', 'pistol']);
  });

  it('D-HW43: only the last step of a list is required of a sheet; the earlier steps are optional', () => {
    for (const id of ['black_mage', 'black_wizard', 'monk', 'master']) {
      expect(matrix[id].families, id).toContain('staff');
      expect(matrix[id].drawn, id).not.toContain('heavy');
      expect(matrix[id].optional, id).toEqual(['heavy']);
      expect(matrix[id].profiles, id).toEqual(expect.arrayContaining(['heavy', 'bludgeon']));
    }
    // a hammer, an axe or a great sword still requires the heavy keys
    for (const id of ['warrior', 'knight', 'ninja', 'white_mage', 'white_wizard', 'red_mage', 'red_wizard']) {
      expect(matrix[id].drawn, id).toContain('heavy');
      expect(matrix[id].optional, id).toEqual([]);
    }
  });

  it('D-HW43 resolution: the first step of the list the sheet carries; fellBack only from the global fallback', () => {
    const S = (...p: DrawnProfile[]): Set<DrawnProfile> => new Set(p);
    // a class with heavy keys swings the staff two-handed
    expect(resolveProfile(motion, 'white_mage', 'staff', S('slash', 'heavy', 'punch')))
      .toEqual({ keys: 'heavy', profile: 'heavy', fellBack: false });
    // without them: the slash keys with the bludgeon profile, the list's own later step, so no fallback
    expect(resolveProfile(motion, 'black_mage', 'staff', S('slash', 'thrust', 'punch')))
      .toEqual({ keys: 'slash', profile: 'bludgeon', fellBack: false });
    // every step of the list missing: the global fallback (punch, thrust, slash, attack)
    expect(resolveProfile(motion, 'black_mage', 'staff', S('thrust')))
      .toEqual({ keys: 'thrust', profile: 'thrust', fellBack: true });
    expect(resolveProfile(motion, 'black_mage', 'staff', S())).toEqual({ keys: 'attack', profile: 'attack', fellBack: true });
    // a single-profile family is unchanged
    expect(resolveProfile(motion, 'warrior', 'axe', S('slash', 'heavy'))).toEqual({ keys: 'heavy', profile: 'heavy', fellBack: false });
    expect(resolveProfile(motion, 'warrior', 'axe', S('slash'))).toEqual({ keys: 'slash', profile: 'slash', fellBack: true });
    // profileFor: the step the sheet plays; with no sheet (or none of the list on it) the last, guaranteed step
    expect(profileFor(motion, 'white_mage', 'staff', S('slash', 'heavy'))).toBe('heavy');
    expect(profileFor(motion, 'black_mage', 'staff', S('slash'))).toBe('bludgeon');
    expect(profileFor(motion, 'black_mage', 'staff')).toBe('bludgeon');
    expect(profileFor(motion, 'warrior', 'sword')).toBe('slash');
  });

  it('D-HW43: a class override may be a list too, and wins over the family (the remix barbarian smashing with a bow)', () => {
    // RA3: the live barbarian has its moves (a class with moves has no override), so the rule is shown without them
    const moves = Object.fromEntries(Object.entries(motion.attackMoves ?? {}).filter(([id]) => id !== 'barbarian'));
    const m: WeaponMotionData = { ...motion, attackMoves: moves, classes: { ...motion.classes, barbarian: { override: { bow: ['heavy', 'slash'], staff: 'thrust' } } } };
    expect(validateWeaponMotion(m)).toBe(m);
    expect(resolveProfile(m, 'barbarian', 'bow', new Set(['slash', 'heavy']))).toEqual({ keys: 'heavy', profile: 'heavy', fellBack: false });
    expect(resolveProfile(m, 'barbarian', 'bow', new Set(['slash']))).toEqual({ keys: 'slash', profile: 'slash', fellBack: false });
    expect(resolveProfile(m, 'barbarian', 'staff', new Set(['slash', 'heavy', 'thrust'])).profile).toBe('thrust');
    expect(resolveProfile(m, 'warrior', 'bow', new Set(['slash', 'heavy', 'bow'])).profile).toBe('bow');
  });

  it('D-HW43: the validator refuses an empty list, an unknown profile, a duplicate and a non-profile value', () => {
    const raw = read('assets/data/weapon-motion.yaml') as { families: Record<string, unknown> };
    const withStaff = (v: unknown): unknown => ({ ...raw, families: { ...raw.families, staff: v } });
    expect(() => validateWeaponMotion(withStaff([]))).toThrow(/families\.staff/);
    expect(() => validateWeaponMotion(withStaff(['heavy', 'kick']))).toThrow(/families\.staff/);
    expect(() => validateWeaponMotion(withStaff(['heavy', 'heavy']))).toThrow(/families\.staff/);
    expect(() => validateWeaponMotion(withStaff(['heavy', 'attack']))).toThrow(/families\.staff/);
    expect(() => validateWeaponMotion(withStaff({ first: 'heavy' }))).toThrow(/families\.staff/);
    expect(() => validateWeaponMotion(withStaff(['slash']))).not.toThrow();
    expect(() => validateWeaponMotion(withStaff('bludgeon'))).not.toThrow();
    const over = (v: unknown): unknown => ({ ...raw, classes: { x: { override: { sword: v } } } });
    expect(() => validateWeaponMotion(over([]))).toThrow(/override\.sword/);
    expect(() => validateWeaponMotion(over(['thrust', 'kick']))).toThrow(/override\.sword/);
    expect(() => validateWeaponMotion(over(['thrust', 'thrust']))).toThrow(/override\.sword/);
    expect(() => validateWeaponMotion(over(['thrust', 'slash']))).not.toThrow();
  });

  it('the validator refuses a chain that does not end on attack and an unknown override', () => {
    const raw = read('assets/data/weapon-motion.yaml') as Record<string, unknown>;
    expect(() => validateWeaponMotion({ ...raw, fallback: ['punch'] })).toThrow(/fallback/);
    expect(() => validateWeaponMotion({ ...raw, classes: { x: { override: { sword: 'kick' } } } })).toThrow(/override/);
  });
});

/**
 * D-HW43: what every equippable family (and bare hands) plays on each classic class's committed `<class>@hw` sheet,
 * as `profile` or `profile>keys` when the two differ. Pinned: the staff is swung on the heavy keys by the seven
 * classes whose sheets carry them and plays bludgeon on the slash keys for the rest. A sheet that gains or loses a
 * profile's keys, or a changed family list, fails here first: update the row with the new result.
 */
const PLAYS: Record<string, Record<string, string>> = {
  warrior: { sword: 'slash', katana: 'slash', great_sword: 'heavy', rapier: 'thrust', knife: 'thrust', axe: 'heavy', hammer: 'heavy', staff: 'heavy', unarmed: 'punch' },
  knight: { sword: 'slash', katana: 'slash', great_sword: 'heavy', rapier: 'thrust', knife: 'thrust', axe: 'heavy', hammer: 'heavy', staff: 'heavy', claw: 'punch', unarmed: 'punch' },
  thief: { sword: 'slash', katana: 'slash', rapier: 'thrust', knife: 'thrust', unarmed: 'punch' },
  ninja: { sword: 'slash', katana: 'slash', great_sword: 'heavy', rapier: 'thrust', knife: 'thrust', axe: 'heavy', hammer: 'heavy', staff: 'heavy', nunchaku: 'flail', claw: 'punch', unarmed: 'punch' },
  monk: { katana: 'slash', staff: 'bludgeon>slash', nunchaku: 'flail', unarmed: 'punch' },
  master: { katana: 'slash', staff: 'bludgeon>slash', nunchaku: 'flail', unarmed: 'punch' },
  white_mage: { katana: 'slash', hammer: 'heavy', staff: 'heavy', unarmed: 'punch' },
  white_wizard: { katana: 'slash', hammer: 'heavy', staff: 'heavy', unarmed: 'punch' },
  black_mage: { katana: 'slash', knife: 'thrust', staff: 'bludgeon>slash', unarmed: 'punch' },
  black_wizard: { katana: 'slash', knife: 'thrust', staff: 'bludgeon>slash', claw: 'punch', unarmed: 'punch' },
  red_mage: { sword: 'slash', katana: 'slash', great_sword: 'heavy', rapier: 'thrust', knife: 'thrust', staff: 'heavy', unarmed: 'punch' },
  red_wizard: { sword: 'slash', katana: 'slash', great_sword: 'heavy', rapier: 'thrust', knife: 'thrust', staff: 'heavy', claw: 'punch', unarmed: 'punch' },
};

/** Pass RA (docs/REMIX_ATTACK_PLAN.md 6): the sheets imported in the new-class form: move keys (`mv_<id>_k1..k3`), no
 *  profile keys. Their core attack frames are their first move's, which every family plays until the class has its
 *  `attackMoves` row. */
const MOVE_SHEETS = ['legionnaire', 'centurion', 'hunter', 'ranger', 'barbarian', 'berserker', 'beastmaster', 'summoner', 'gravity_adept', 'void_walker', 'arquebusier', 'rifleman', 'ronin', 'samurai', 'fencer', 'duelist', 'aeronaut', 'sky_captain', 'witch_hunter', 'inquisitor', 'dancer_hero', 'blade_dancer', 'diver', 'abyssal_knight', 'landsknecht', 'dragoon', 'shieldmaiden', 'valkyrie', 'tinker', 'machinist', 'cleric', 'paladin', 'clockmaker', 'chronomancer', 'apothecary', 'plague_doctor', 'shaman', 'druid', 'bard', 'virtuoso', 'rune_knight', 'mystic_warrior', 'warlock', 'necromancer', 'scholar_hero', 'sage_hero', 'automaton', 'android', 'dark_fighter_hero', 'death_knight_hero'];

describe('D-HW43: the attack each family plays on the committed classic sheets', () => {
  it.each(Object.keys(PLAYS))('%s: every equippable family resolves to its pinned profile, none through the global fallback', (id) => {
    const r = matrix[id].resolved;
    expect(r, `${id}@hw is in the atlas`).toBeDefined();
    const got = Object.fromEntries(Object.entries(r!).map(([f, x]) => [f, x.profile === x.keys ? x.keys : `${x.profile}>${x.keys}`]));
    expect(got).toEqual(PLAYS[id]);
    expect(Object.keys(got)).toEqual([...matrix[id].families, 'unarmed']);
    expect(Object.entries(r!).filter(([, x]) => x.fellBack).map(([f]) => f)).toEqual([]);
  });

  it('D-HW48: every `@hw` sheet of the built atlas has its pinned row (a new class\'s sheet adds its row to PLAYS)', () => {
    expect(Object.keys(sheets).sort()).toEqual([...Object.keys(PLAYS), ...MOVE_SHEETS].sort());
  });

  it.each(MOVE_SHEETS)('pass RA: %s, a sheet of move keys, has no profile keys: every family ends on the core attack frames', (id) => {
    expect([...sheetProfiles(sheets[id])]).toEqual([]);
    expect(sheets[id].filter((p) => /^mv_[a-z0-9_]+_k[123]$/.test(p)).length % 3).toBe(0);
    for (const x of Object.values(matrix[id].resolved!)) expect(x.keys).toBe('attack');
    for (const p of ['atk_wind1', 'atk_wind2', 'atk_mid', 'attack', 'atk_follow']) expect(sheets[id]).toContain(p);
  });

  it('a class with no redrawn sheet gets no resolved row', () => {
    const none = classes.find((c) => !sheets[c.id]);
    if (none) expect(matrix[none.id].resolved).toBeUndefined();
  });
});
