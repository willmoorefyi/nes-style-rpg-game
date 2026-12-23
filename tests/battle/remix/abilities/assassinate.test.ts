/**
 * Abilities step A5 (docs/REMIX_ABILITIES_PLAN.md 7, 12.8): Assassinate. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import type { BattleCommand } from '../../../../src/battle/BattleCommands.js';
import { killChance } from '../../../../src/battle/remix/abilities/assassinate.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { abilityBattle, tame, turnOf } from '../../../helpers/remixAbilityBattle.js';
import { installRemix } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const NIN = 'party_3';
const record = () => RemixWorld.rules!.battle!.abilities!.find((a) => a.id === 'assassinate')!;
const use = (targetId = 'enemy_0') => (id: string): BattleCommand | null => (id === NIN ? { type: 'ability', actorId: NIN, abilityId: 'assassinate', targetId } : null);
const fight = (id: string): BattleCommand | null => (id === NIN ? { type: 'fight', actorId: NIN, targetId: 'enemy_0' } : null);
const total = (a: { damageEvents: Array<{ damage: number }> }): number => a.damageEvents.reduce((s, e) => s + e.damage, 0);

describe('Assassinate', () => {
  it('the record: the ninja; a kill at 25 % at level, 40 % at most; a boss takes criticals at x1.5; recovery 1.2; cooldown 4', () => {
    expect(record()).toMatchObject({ classes: ['ninja'], effect: 'assassinate', target: 'enemy', chance: 25, most: 40, power: 1.5, recovery: 1.2, cooldown: 4 });
  });

  it('the chance: chance + level - the enemy\'s level, capped, halved against a higher level, never under 0', () => {
    const m = abilityBattle(5, [tame('ogre')], 5, 'R');
    const ogre = m.livingEnemies[0], level = ogre.data.level!;
    expect(killChance(record(), level, ogre)).toBe(25);
    expect(killChance(record(), level + 10, ogre)).toBe(35);
    expect(killChance(record(), level + 40, ogre)).toBe(40);
    expect(killChance(record(), level - 5, ogre)).toBe(10);
    expect(killChance(record(), level - 30, ogre)).toBe(0);
  });

  it('a non-boss falls outright about a quarter of the time; a failure deals nothing and costs the turn and the cooldown', () => {
    let kills = 0;
    for (let seed = 1; seed <= 120; seed++) {
      const m = abilityBattle(5, [tame('ogre'), tame('ogre')], seed, 'R');
      const a = turnOf(m, NIN, use());
      expect(a.abilityName).toBe('Assassin');
      expect(m.abilities.turnsLeft(NIN, 'assassinate')).toBe(4);
      if (m.allEnemies[0].currentHp <= 0) { kills++; expect(a.messages.some((l) => / defeated!$/.test(l.text))).toBe(true); continue; }
      expect(a.damageEvents).toEqual([]);
      expect(a.messages[0].text).toMatch(/ found no opening\.$/);
    }
    expect(kills / 120).toBeGreaterThan(0.15);
    expect(kills / 120).toBeLessThan(0.36);
  });

  it('an enemy protected against death is unaffected', () => {
    const m = abilityBattle(5, [tame('ogre', { protect: ['death'] }), tame('ogre')], 2, 'R');
    const a = turnOf(m, NIN, use());
    expect(a.abilityName).toBe('Assassin');
    expect(a.messages[0].text).toBe('Unaffected.');
    expect(a.damageEvents).toEqual([]);
    expect(m.allEnemies[0].currentHp).toBeGreaterThan(0);
  });

  it('a boss is struck instead: every landed strike a critical, about three times a plain Fight', () => {
    const mean = (ability: boolean): number => {
      let sum = 0, n = 0;
      for (let seed = 1; n < 80; seed++) {
        const m = abilityBattle(5, [tame('ashen_queen')], seed, 'R');
        const a = turnOf(m, NIN, ability ? use() : fight);
        if (a.missed) continue;
        if (ability) expect(a.damageEvents.every((e) => e.isCrit)).toBe(true);
        sum += total(a); n++;
      }
      return sum / n;
    };
    const ratio = mean(true) / mean(false);
    expect(ratio).toBeGreaterThan(2.3);
    expect(ratio).toBeLessThan(3.6);
  });
});
