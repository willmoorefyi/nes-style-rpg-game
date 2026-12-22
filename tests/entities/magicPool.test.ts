/**
 * Abilities step A2 (docs/REMIX_ABILITIES_PLAN.md 4, 14): the pool's arithmetic, by hand. The rule here is the one
 * `assets/data/remix/access.yaml` gives the black and white lines (base 10) and the red line (base 6).
 */
import { describe, expect, it } from 'vitest';
import { castLabel, poolCasts, poolCost, poolLine, poolMax } from '../../src/entities/magicPool.js';
import type { MagicPoolRule } from '../../src/types/index.js';

const COSTS = [2, 4, 7, 10, 14, 19, 25, 32];
const mage: MagicPoolRule = { base: 10, perLevel: 5, intDiv: 4, costs: COSTS };
const red: MagicPoolRule = { base: 6, perLevel: 5, intDiv: 4, costs: COSTS };

describe('poolMax: base + perLevel x (level - 1) + floor(INT / intDiv)', () => {
  it.each([[1, 20, 15], [10, 37, 64], [25, 60, 145], [40, 99, 229]])('a mage at level %i with INT %i has %i', (level, int, max) => {
    expect(poolMax(mage, level, int)).toBe(max);
  });
  it.each([[1, 10, 8], [10, 22, 56], [25, 40, 136], [40, 60, 216]])('a red mage at level %i with INT %i has %i', (level, int, max) => {
    expect(poolMax(red, level, int)).toBe(max);
  });
  it('intDiv 0 leaves intelligence out (the Powder pool of step A5)', () => {
    expect(poolMax({ base: 4, perLevel: 1, intDiv: 0, costs: [1] }, 10, 99)).toBe(13);
  });
});

describe('costs and casts', () => {
  it('a spell of level L costs costs[L - 1]; a level the table lacks or prices at 0 is not paid for', () => {
    expect([1, 2, 3, 4, 5, 6, 7, 8].map((l) => poolCost(mage, l))).toEqual(COSTS);
    expect(poolCost(mage, 9)).toBeUndefined();
    expect(poolCost({ ...mage, costs: [2, 0] }, 2)).toBeUndefined();
  });
  it('casts are whole: 13 points pay for six level-1, three level-2, one level-3 or level-4 and no level-5 spell', () => {
    expect([1, 2, 3, 4, 5].map((l) => poolCasts(mage, l, 13))).toEqual([6, 3, 1, 1, 0]);
    expect(poolCasts(mage, 9, 999)).toBe(0);
  });
});

describe('labels', () => {
  const caster = (mp?: MagicPoolRule) => ({ classData: { mp }, mp: 41, maxMp: 96, getSpellCharges: () => 3 });
  it('a pool shows the cost and "MP 41/96"; charges show the count and no line', () => {
    expect(castLabel(caster(mage), 3)).toBe('7MP');
    expect(poolLine(caster(mage))).toBe('MP 41/96');
    expect(castLabel(caster(), 3)).toBe('3');
    expect(poolLine(caster())).toBeNull();
  });
  it('a pool with its own name uses it', () => {
    expect(castLabel(caster({ ...mage, name: 'PW' }), 1)).toBe('2PW');
    expect(poolLine(caster({ ...mage, name: 'PW' }))).toBe('PW 41/96');
  });
});
