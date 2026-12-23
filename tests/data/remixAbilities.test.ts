/**
 * Abilities step A4a (docs/REMIX_ABILITIES_PLAN.md 6.1): `assets/data/remix/abilities.yaml` validates; its classes
 * exist; names fit the menu row; a bad record is refused with a reason.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { ABILITIES_PER_CLASS, ABILITY_EFFECTS, ABILITY_NAME_MAX, validateAbilities } from '../../src/data/remix/remixAbilities.js';

const FILE = parse(readFileSync('assets/data/remix/abilities.yaml', 'utf-8')) as unknown;
const CLASSES = new Set((parse(readFileSync('assets/data/classes.yaml', 'utf-8')) as Array<{ id: string }>).map((c) => c.id));
const ok = { id: 'x', name: 'Xyz', classes: ['warrior'], effect: 'break', target: 'enemy', cooldown: 1 };

describe('abilities.yaml', () => {
  const abilities = validateAbilities(FILE);

  it('validates; every class id is a class; every name fits eight characters; every effect has a function', () => {
    expect(abilities.length).toBeGreaterThan(0);
    for (const a of abilities) {
      for (const c of a.classes) expect(CLASSES.has(c), `${a.id}: ${c}`).toBe(true);
      expect(a.name.length, a.id).toBeLessThanOrEqual(ABILITY_NAME_MAX);
      expect(ABILITY_EFFECTS).toContain(a.effect);
    }
  });

  it('steps A4a, A4b, A5: the lines of parties S and R; no other class has an ability yet', () => {
    const by = (cls: string): string[] => abilities.filter((a) => a.classes.includes(cls)).map((a) => a.id);
    expect(by('warrior')).toEqual(['break']);
    expect(by('knight')).toEqual(['break', 'cover', 'sentinel']);
    expect(by('barbarian')).toEqual(['shout']);
    expect(by('berserker')).toEqual(['shout', 'rage']);
    expect(by('monk')).toEqual(['focus']);
    expect(by('master')).toEqual(['focus_m', 'burst']);
    expect(by('thief')).toEqual(['steal']);
    expect(by('ninja')).toEqual(['steal_n', 'assassinate']);
    expect(by('hunter')).toEqual(['aim']);
    expect(by('ranger')).toEqual(['aim', 'barrage']);
    expect(by('arquebusier')).toEqual(['steady']);
    expect(by('rifleman')).toEqual(['steady', 'rounds']);
    expect([...new Set(abilities.flatMap((a) => a.classes))].sort()).toEqual(
      ['arquebusier', 'barbarian', 'berserker', 'hunter', 'knight', 'master', 'monk', 'ninja', 'ranger', 'rifleman', 'thief', 'warrior']);
  });

  it('a passive ability has no cooldown, and every class with two listed abilities has a menu verb', () => {
    for (const a of abilities.filter((x) => x.passive)) expect(a.cooldown, a.id).toBe(0);
    const access = parse(readFileSync('assets/data/remix/access.yaml', 'utf-8')) as { rules?: { battle?: { abilityVerbs?: Record<string, string> } } };
    const verbs = access.rules?.battle?.abilityVerbs ?? {};
    for (const cls of new Set(abilities.flatMap((a) => a.classes))) {
      if (abilities.filter((a) => a.classes.includes(cls) && !a.passive).length > 1) expect(verbs[cls], cls).toBeTruthy();
    }
  });

  it('no class has more than three', () => {
    const count = new Map<string, number>();
    for (const a of abilities) for (const c of a.classes) count.set(c, (count.get(c) ?? 0) + 1);
    expect(Math.max(...count.values())).toBeLessThanOrEqual(ABILITIES_PER_CLASS);
  });
});

describe('validateAbilities refuses', () => {
  it.each([
    ['a file that is no list', { break: ok }, /a list of records/],
    ['a record with no id', [{ ...ok, id: '' }], /no id/],
    ['an id used twice', [ok, ok], /used twice/],
    ['a name of nine characters', [{ ...ok, name: 'Ninechars' }], /name/],
    ['no classes', [{ ...ok, classes: [] }], /classes/],
    ['an unknown effect', [{ ...ok, effect: 'explode' }], /unknown effect explode/],
    ['an unknown target', [{ ...ok, target: 'everyone' }], /unknown target/],
    ['a negative cooldown', [{ ...ok, cooldown: -1 }], /cooldown/],
    ['a zero power', [{ ...ok, power: 0 }], /power/],
    ['a fourth ability for one class', [1, 2, 3, 4].map((i) => ({ ...ok, id: `a${i}` })), /more than 3/],
  ])('%s', (_name, raw, why) => {
    expect(() => validateAbilities(raw)).toThrow(why);
  });
});
