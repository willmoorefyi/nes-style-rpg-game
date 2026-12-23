/** Step B2: the Remix damage formulas (pure) and the clock's one-off fill. */
import { describe, expect, it } from 'vitest';
import { AtbClock } from '../../../src/battle/remix/AtbClock.js';
import { armourFactor, armourMet, remixPhysical, remixSpellDamage } from '../../../src/battle/remix/remixDamage.js';
import type { AtbRules } from '../../../src/types/remix.js';

/** A fixed stream of random numbers, then 0.5 for ever. */
const seq = (...v: number[]) => { let i = 0; return () => v[i++] ?? 0.5; };

describe('armour as a percentage', () => {
  it('armour 100 halves a hit, armour 0 passes it whole, and a negative armour is 0', () => {
    expect(armourFactor(100)).toBe(0.5);
    expect(armourFactor(0)).toBe(1);
    expect(armourFactor(-20)).toBe(1);
    expect(armourFactor(15)).toBeCloseTo(100 / 115, 9);
  });
  it('a weapon passes its share of the armour first, then its flat pierce; never under 0', () => {
    expect(armourMet(100, 0.8)).toBeCloseTo(20, 9);
    expect(armourMet(100, 0.25, 10)).toBe(65);
    expect(armourMet(10, 0.5, 30)).toBe(0);
    expect(armourMet(40)).toBe(40);
  });
});

describe('a hero\'s Fight (remixPhysical)', () => {
  const hero = { attack: 20, hitPercent: 32, hits: 2, crit: 0, blind: false };
  it('each landed hit is rand(A, 2A) under the armour, at least 1; a miss adds nothing', () => {
    // hit 1 lands (0 < chance) at the low roll, hit 2 misses (0.999 x 200 >= chance)
    const r = remixPhysical(hero, { evade: 30, armour: 100 }, seq(0, 0, 0.99, 0.999));
    expect(r).toEqual({ damage: 10, hitsLanded: 1, critical: false, hit: true });
    const high = remixPhysical({ ...hero, hits: 1 }, { evade: 30, armour: 0 }, seq(0, 0.9999, 0.99));
    expect(high.damage).toBe(40);
    expect(remixPhysical({ ...hero, attack: 0, hits: 1 }, { evade: 30, armour: 900 }, seq(0, 0, 0.99)).damage).toBe(1);
    expect(remixPhysical({ ...hero, hits: 1 }, { evade: 30, armour: 0 }, seq(0.9999)).hit).toBe(false);
  });
  it('a critical adds a second rand(A, 2A) under the same armour', () => {
    const r = remixPhysical({ ...hero, hits: 1, crit: 200 }, { evade: 30, armour: 100 }, seq(0, 0, 0, 0));
    expect(r.critical).toBe(true);
    expect(r.damage).toBe(20);   // (20 + 20) / 2
  });
  it('a helpless target is easier to hit and a blind attacker harder (the classic land roll)', () => {
    const roll = 0.86;   // 172 of 200: chance 168 + 32 - 30 = 170 misses, +40 lands, -40 misses
    expect(remixPhysical({ ...hero, hits: 1 }, { evade: 30, armour: 0 }, seq(roll)).hit).toBe(false);
    expect(remixPhysical({ ...hero, hits: 1 }, { evade: 30, armour: 0, helpless: true }, seq(roll)).hit).toBe(true);
    expect(remixPhysical({ ...hero, hits: 1, blind: true }, { evade: 30, armour: 0, helpless: true }, seq(roll)).hit).toBe(false);
  });
});

describe('a hero\'s damage spell (remixSpellDamage)', () => {
  it('rand(E, 2E) x (1 + INT / intScale) under the ward, with no connect roll', () => {
    expect(remixSpellDamage(20, 'fire', 100, 100, { ward: 0 }, seq(0))).toBe(40);
    expect(remixSpellDamage(20, 'fire', 100, 100, { ward: 100 }, seq(0))).toBe(20);
    expect(remixSpellDamage(20, 'fire', 0, 100, { ward: 0 }, seq(0.9999))).toBe(40);
  });
  it('a weakness is x1.5, a resistance x0.5, and the hit is at least 1', () => {
    expect(remixSpellDamage(20, 'fire', 0, 100, { ward: 0, weakness: 'fire' }, seq(0))).toBe(30);
    expect(remixSpellDamage(20, 'fire', 0, 100, { ward: 0, resist: 'fire' }, seq(0))).toBe(10);
    expect(remixSpellDamage(0, 'fire', 0, 100, { ward: 0 }, seq(0))).toBe(1);
  });
});

describe('the clock\'s next fill (recovery and reload)', () => {
  const RULES = { busy: 1.6, meanStage: 1.2, paceExp: 0.45, fill: { min: 0.8, max: 30 }, personal: { min: 0.7, max: 1.4 }, ref: {},
    haste: { rate: 1.5, seconds: 40 }, slow: { rate: 0.67, seconds: 30 }, openingMax: 0.4, stage: {} } as unknown as AtbRules;
  const clock = () => new AtbClock(RULES, ['u0', 'u1', 'u2', 'u3'].map((id) => ({ id, pace: 4, active: () => true })));
  it('a factor multiplies the fill that follows, a pace replaces the unit\'s own; a plain reset clears either', () => {
    const c = clock();
    expect(c.fillSeconds('u0')).toBeCloseTo(3, 9);
    c.reset('u0', { factor: 1.2 });
    expect(c.fillSeconds('u0')).toBeCloseTo(3.6, 9);
    expect(c.fillSeconds('u1')).toBeCloseTo(3, 9);
    c.reset('u0', { pace: 2 });
    expect(c.fillSeconds('u0')).toBeCloseTo(6, 9);
    c.reset('u0');
    expect(c.fillSeconds('u0')).toBeCloseTo(3, 9);
  });
  it('the next fill holds until the gauge is next emptied, and the first gauge is the usual one', () => {
    const c = clock();
    c.advance(3);
    expect(c.isFull('u0')).toBe(true);   // loaded at the start
    c.reset('u0', { factor: 2 });
    c.advance(3);
    expect(c.gauge('u0')).toBeCloseTo(50, 6);
    c.advance(3);
    expect(c.isFull('u0')).toBe(true);
    expect(c.fillSeconds('u0')).toBeCloseTo(6, 9);   // still the slow fill, until the next reset
  });
});
