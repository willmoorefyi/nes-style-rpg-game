/**
 * Classic fix (2026-12-21, found by pass TD): FAST and SLOW wrote an `agility` buff that nothing read. They now drive
 * the original's hit multiplier (docs/orig-facts/facts.md "Buffs/debuffs"): FAST doubles the hits (never more than twice),
 * SLOW takes an attack down to one hit; both end with the battle.
 */
import { describe, expect, it } from 'vitest';
import { HIT_MULT, enemyHits, hitsUnder, partyHits } from '../../src/battle/CombatStats.js';
import { StatusTracker } from '../../src/battle/StatusEffects.js';
import { Character } from '../../src/entities/Character.js';
import type { EnemyInstance } from '../../src/battle/types.js';
import type { CharacterClassData, EnemyData } from '../../src/types/index.js';

const fighter: CharacterClassData = {
  id: 'warrior', name: 'Warrior',
  baseStats: { hp: 35, strength: 20, agility: 5, intelligence: 1, vitality: 10, luck: 5 },
  statGrowth: { hp: 10, strength: 3, agility: 1, intelligence: 0, vitality: 2, luck: 1 },
  hitPercent: { base: 10, growth: 3 }, magicDefense: { base: 15, growth: 3 }, spellCharges: [],
} as unknown as CharacterClassData;
const ogre = { id: 'ogre', name: 'Ogre', stats: { hp: 100, attack: 20, defense: 5, magicDefense: 10, hits: 3 } } as unknown as EnemyData;
const foe = (data: EnemyData): EnemyInstance =>
  ({ id: 'enemy_0', data, currentHp: data.stats.hp, status: new StatusTracker(), buffs: new Map(), displayName: data.name });

describe('FAST and SLOW: the original\'s hit multiplier', () => {
  it('the rule: x1 by default, x2 under FAST (two casts are still x2), one hit under SLOW, FAST on SLOW is x1 (invariant)', () => {
    expect(hitsUnder(3, 0)).toBe(3);
    expect(hitsUnder(3, 1)).toBe(6);
    expect(hitsUnder(3, 2)).toBe(6);
    expect(hitsUnder(3, -1)).toBe(1);
    expect(hitsUnder(3, -2)).toBe(1);
    expect(hitsUnder(1, -1)).toBe(1);
  });

  it('a hero under FAST strikes twice as often; the buff ends with the battle', () => {
    const hero = new Character({ name: 'A', classData: fighter, level: 12 });
    const base = partyHits(hero);
    expect(base).toBeGreaterThan(1);
    hero.applyBuff(HIT_MULT, 1);
    expect(partyHits(hero)).toBe(base * 2);
    hero.clearBattleState();
    expect(partyHits(hero)).toBe(base);
  });

  it('an enemy under SLOW strikes once; a boss phase\'s extra hits are multiplied too', () => {
    const e = foe(ogre);
    expect(enemyHits(e)).toBe(3);
    e.buffs.set(HIT_MULT, -1);
    expect(enemyHits(e)).toBe(1);
    e.buffs.set(HIT_MULT, 1);
    e.buffs.set('hits', 1);
    expect(enemyHits(e)).toBe(8);
  });
});
