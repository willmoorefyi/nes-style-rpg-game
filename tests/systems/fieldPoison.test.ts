/**
 * Pass CG-6 (docs/CLASSIC_GAPS_PLAN.md 9; the NES original, DIS bank_0F `MapPoisonDamage`): a poisoned member loses 1 HP per
 * completed step, never below 1; on every standard map, and on the world map only on foot.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { Character } from '../../src/entities/Character.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { stepPoison } from '../../src/systems/fieldPoison.js';
import { loadRealRegistries } from '../helpers/realData.js';

const member = (hp: number, poison = true): Character => {
  const c = new Character({ name: 'A', classData: ClassRegistry.getClass('warrior')!, level: 5 });
  c.currentHp = hp;
  if (poison) c.statusTracker.apply('poison');
  return c;
};

describe('CG-6: field poison (NES)', () => {
  beforeAll(loadRealRegistries);

  it('1 HP per step for the poisoned only, never below 1', () => {
    const a = member(10);
    const b = member(10, false);
    const c = member(1);
    expect(stepPoison([a, b, c], false, 'walking')).toEqual([a]);
    expect([a.currentHp, b.currentHp, c.currentHp]).toEqual([9, 10, 1]);
  });

  it('every standard map; the world map on foot only', () => {
    for (const mode of ['canoe', 'ship', 'airship'] as const) {
      const a = member(10);
      expect(stepPoison([a], true, mode)).toEqual([]);
      expect(a.currentHp).toBe(10);
    }
    const w = member(10);
    stepPoison([w], true, 'walking');
    expect(w.currentHp).toBe(9);
  });

  it('the fallen and the stoned are untouched', () => {
    const dead = member(0);
    const stone = member(10);
    stone.statusTracker.apply('stone');
    stepPoison([dead, stone], false, 'walking');
    expect([dead.currentHp, stone.currentHp]).toEqual([0, 10]);
  });
});
