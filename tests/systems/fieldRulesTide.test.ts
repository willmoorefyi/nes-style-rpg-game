/**
 * CS-6 (docs/CLASSIC_SITES_PLAN.md 3.1 M11): the pure step counters. The tide is low for `period` steps, high for the
 * next `period`, and so on; a flame burns `steps` steps from its lever, and the lever relights it at full burn at any
 * time; the solver's probes forbid a derived flag; the validator refuses a `once` lever on a start flag.
 */
import { describe, expect, it } from 'vitest';
import { counterStep, derivedFlags, splitProgress, startTimers, TIDE, timerKey } from '../../src/systems/fieldRulesTide.js';
import { validateTideFields } from '../../src/core/schemaValidationTide.js';

const map = {
  tide: { period: 3, highFlag: 'CS21_HIGH' },
  timers: [{ id: 'f', startFlag: 'CS26_KINDLE', litFlag: 'CS26_FLAME', steps: 5 }],
};

const walk = (n: number, c: Map<string, number> = new Map()): Map<string, number> => {
  for (let i = 0; i < n; i++) c = counterStep(map, c);
  return c;
};

describe('fieldRulesTide', () => {
  it('the tide turns every period steps, low first, and the counter wraps', () => {
    const high = [...Array(13).keys()].map((n) => derivedFlags(map, walk(n)).has('CS21_HIGH'));
    expect(high).toEqual([false, false, false, true, true, true, false, false, false, true, true, true, false]);
    expect(walk(6).has(TIDE)).toBe(false);   // back to 0: dropped, so a state's key repeats
  });

  it('a flame burns its steps and goes out; the lever relights it at full burn, even while lit', () => {
    let c = startTimers(map, new Map(), ['CS26_KINDLE']);
    expect(derivedFlags(map, c).has('CS26_FLAME')).toBe(true);
    c = walk(4, c);
    expect(c.get(timerKey('f'))).toBe(1);
    c = startTimers(map, c, ['CS26_KINDLE']);
    expect(c.get(timerKey('f'))).toBe(5);
    c = walk(5, c);
    expect(derivedFlags(map, c).has('CS26_FLAME')).toBe(false);
    expect(c.has(timerKey('f'))).toBe(false);
  });

  it('a forbidden flag never appears; progress splits into sequences and counters', () => {
    const c = startTimers(map, new Map(), ['CS26_KINDLE']);
    expect(derivedFlags(map, c, new Set(['CS26_FLAME'])).size).toBe(0);
    const { seq, counters } = splitProgress([['s', 2], ['#tide', 4], ['#timer:f', 3]]);
    expect([...seq]).toEqual([['s', 2]]);
    expect([...counters]).toEqual([['#tide', 4], ['#timer:f', 3]]);
  });

  it('the validator refuses a once lever on a start flag, a lever on a derived flag and a bad period', () => {
    expect(() => validateTideFields({ ...map, inspect: [{ x: 0, y: 0, text: ['x'], setFlag: 'CS26_KINDLE' }] })).not.toThrow();
    expect(() => validateTideFields({ ...map, inspect: [{ x: 0, y: 0, text: ['x'], setFlag: 'CS26_KINDLE', once: true }] })).toThrow(/once/);
    expect(() => validateTideFields({ ...map, inspect: [{ x: 0, y: 0, text: ['x'], toggleFlag: 'CS21_HIGH' }] })).toThrow(/derived/);
    expect(() => validateTideFields({ tide: { period: 1, highFlag: 'CS21_HIGH' } })).toThrow(/period/);
    expect(() => validateTideFields({ timers: [{ id: 'f', startFlag: 'CS26_A', litFlag: 'CS26_A', steps: 9 }] })).toThrow(/own/);
  });
});
