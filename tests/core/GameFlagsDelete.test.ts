/** Pass CS (docs/CLASSIC_SITES_PLAN.md 3.2 G6, M2): `GameFlags.delete` and the site flag rule. */
import { describe, expect, it } from 'vitest';
import { GameFlags, isKnownFlag, SITE_FLAG } from '../../src/core/GameFlags.js';

describe('GameFlags.delete', () => {
  it('clears a set flag and reports it, and is a no-op on an unset one', () => {
    const f = new GameFlags();
    f.set('CS01_DOOR_A');
    expect(f.delete('CS01_DOOR_A')).toBe(true);
    expect(f.has('CS01_DOOR_A')).toBe(false);
    expect(f.delete('CS01_DOOR_A')).toBe(false);
    expect(f.toJSON()).toEqual({});
  });
});

describe('SITE_FLAG (D-CS2)', () => {
  it('accepts CS<nn>_ and CHEST_CS<nn>_ flags and isKnownFlag knows them', () => {
    for (const f of ['CS01_DOOR_A', 'CHEST_CS03_PLUNDER', 'CS28_BOSS']) {
      expect(SITE_FLAG.test(f)).toBe(true);
      expect(isKnownFlag(f)).toBe(true);
    }
  });

  it('RED: a bad site flag is no site flag', () => {
    for (const f of ['CS1_DOOR', 'CS01_', 'cs01_door', 'CHEST_CS01', 'XCS01_A']) expect(SITE_FLAG.test(f)).toBe(false);
    expect(isKnownFlag('CS1_DOOR')).toBe(false);
  });
});
