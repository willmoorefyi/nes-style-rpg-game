/**
 * The Remix battle clock (docs/REMIX_ATB_CORE_PLAN.md 1.1, acceptance B1a.1): the scale, the clamps, Haste and Slow,
 * what is out of play, and the cap at 100.
 */
import { describe, expect, it } from 'vitest';
import { AtbClock, type ClockUnit } from '../../../src/battle/remix/AtbClock.js';
import type { AtbRules } from '../../../src/types/remix.js';

const RULES = {
  busy: 1.6, meanStage: 1.2, paceExp: 0.45, fill: { min: 0.8, max: 30 }, personal: { min: 0.7, max: 1.4 }, ref: {},
  haste: { rate: 1.5, seconds: 40 }, slow: { rate: 0.67, seconds: 30 }, openingMax: 0.4, stage: {},
} as unknown as AtbRules;

function units(paces: number[]): { list: ClockUnit[]; alive: boolean[] } {
  const alive = paces.map(() => true);
  return { alive, list: paces.map((pace, i) => ({ id: `u${i}`, pace, active: () => alive[i] })) };
}

describe('AtbClock', () => {
  it('the scale is busy / (meanStage x the paces in play); a gauge fills in 1 / (pace x scale) seconds', () => {
    const { list } = units([4, 4, 2, 6]);
    const clock = new AtbClock(RULES, list);
    expect(clock.scale()).toBeCloseTo(1.6 / (1.2 * 16), 9);
    expect(clock.fillSeconds('u0')).toBeCloseTo(3, 9);
    expect(clock.fillSeconds('u2')).toBeCloseTo(6, 9);
    clock.advance(1.5);
    expect(clock.gauge('u0')).toBeCloseTo(50, 6);
    expect(clock.gauge('u2')).toBeCloseTo(25, 6);
    expect(clock.gauge('u3')).toBeCloseTo(75, 6);
  });

  it('a gauge stops at 100 and stays there until it is reset', () => {
    const clock = new AtbClock(RULES, units([4, 4]).list);
    clock.advance(100);
    expect(clock.gauge('u0')).toBe(100);
    expect(clock.isFull('u0')).toBe(true);
    clock.reset('u0');
    expect(clock.gauge('u0')).toBe(0);
    expect(clock.isFull('u1')).toBe(true);
  });

  it('the scale is read again when a combatant falls: the others fill faster, the battle keeps its tempo', () => {
    const { list, alive } = units([4, 4, 4, 4]);
    const clock = new AtbClock(RULES, list);
    expect(clock.fillSeconds('u0')).toBeCloseTo(3, 9);
    alive[3] = false;
    expect(clock.fillSeconds('u0')).toBeCloseTo(2.25, 9);
    expect(clock.fillSeconds('u3')).toBe(Infinity);
    clock.advance(1);
    expect(clock.gauge('u3')).toBe(0);
    alive[3] = true;
    expect(clock.fillSeconds('u0')).toBeCloseTo(3, 9);
  });

  it('the fill time is clamped to 0.8 and 30 seconds', () => {
    expect(new AtbClock(RULES, units([5]).list).fillSeconds('u0')).toBeCloseTo(0.8, 9);   // alone: 0.75 s unclamped
    const crowd = new AtbClock(RULES, units([0.1, ...Array<number>(9).fill(10)]).list);
    expect(crowd.fillSeconds('u0')).toBe(30);
  });

  it('Haste x1.5 for 40 s and Slow x0.67 for 30 s multiply the own rate only, and run out', () => {
    const clock = new AtbClock(RULES, units([4, 4, 4, 4]).list);
    expect(clock.setSpeed('u0', 'haste')).toBe('set');
    expect(clock.setSpeed('u1', 'slow')).toBe('set');
    expect(clock.fillSeconds('u0')).toBeCloseTo(2, 9);
    expect(clock.fillSeconds('u1')).toBeCloseTo(3 / 0.67, 9);
    expect(clock.fillSeconds('u2')).toBeCloseTo(3, 9);
    clock.advance(30);
    expect(clock.speedOf('u1')).toBeNull();
    expect(clock.speedOf('u0')).toBe('haste');
    clock.advance(10);
    expect(clock.speedOf('u0')).toBeNull();
  });

  it('Haste on a slowed combatant takes the Slow off, and the other way round', () => {
    const clock = new AtbClock(RULES, units([4, 4]).list);
    clock.setSpeed('u0', 'slow');
    expect(clock.setSpeed('u0', 'haste')).toBe('cancelled');
    expect(clock.speedOf('u0')).toBeNull();
  });

  it('a held gauge does not fill; untilNext is the time to the next full gauge', () => {
    const clock = new AtbClock(RULES, units([4, 4, 2, 6]).list);
    clock.hold('u3', true);
    expect(clock.untilNext()).toBeCloseTo(3, 9);
    clock.advance(clock.untilNext());
    expect(clock.isFull('u0')).toBe(true);
    expect(clock.gauge('u3')).toBe(0);
    clock.hold('u3', false);
    expect(clock.untilNext()).toBeCloseTo(2, 9);
  });

  it('set gives a gauge a share of a fill', () => {
    const clock = new AtbClock(RULES, units([4]).list);
    clock.set('u0', 0.4);
    expect(clock.gauge('u0')).toBeCloseTo(40, 9);
  });
});
