/** Who acts next (docs/REMIX_ATB_CORE_PLAN.md 2): the order from the clock's state; pure. */
import { describe, expect, it } from 'vitest';
import { predictOrder, type PredictUnit } from '../../../src/battle/remix/atbPredict.js';

const UNITS: PredictUnit[] = [
  { id: 'a', gauge: 50, fillSeconds: 4 }, { id: 'b', gauge: 0, fillSeconds: 3 }, { id: 'c', gauge: 100, fillSeconds: 10 },
  { id: 'gone', gauge: 0, fillSeconds: Infinity },
];

describe('predictOrder', () => {
  it('those in line first, then by the time left to fill; an actor starts again from empty after its action', () => {
    expect(predictOrder(UNITS, ['c'], 1, 6)).toEqual(['c', 'a', 'b', 'a', 'b', 'c']);
  });

  it('leaves out a combatant out of play, changes nothing and draws nothing', () => {
    const before = JSON.stringify(UNITS);
    const order = predictOrder(UNITS, [], 1, 8);
    expect(order).not.toContain('gone');
    expect(order).toEqual(predictOrder(UNITS, [], 1, 8));
    expect(JSON.stringify(UNITS)).toBe(before);
  });
});
