/**
 * Abilities step A5 (docs/REMIX_ABILITIES_PLAN.md 7): Steal. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import type { BattleCommand } from '../../../../src/battle/BattleCommands.js';
import { stealChance, stealLoot } from '../../../../src/battle/remix/abilities/steal.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { Inventory } from '../../../../src/entities/Inventory.js';
import { abilityBattle, tame, turnOf } from '../../../helpers/remixAbilityBattle.js';
import { STAGE_LEVEL, installRemix } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const THF = 'party_3';
const rules = () => RemixWorld.rules!.battle!.steal!;
const record = (id: string) => RemixWorld.rules!.battle!.abilities!.find((a) => a.id === id);
const steal = (abilityId: string, targetId = 'enemy_0') => (id: string): BattleCommand | null => (id === THF ? { type: 'ability', actorId: THF, abilityId, targetId } : null);
const said = (a: { messages: Array<{ text: string }> }, re: RegExp): boolean => a.messages.some((m) => re.test(m.text));

describe('Steal', () => {
  it('the records and the table: thief and ninja (+15), cooldown 3; 40 % at level, 10 to 90; stage levels as the kits\'', () => {
    expect(record('steal')).toMatchObject({ classes: ['thief'], effect: 'steal', target: 'enemy', cooldown: 3, power: 1 });
    expect(record('steal_n')).toMatchObject({ classes: ['ninja'], effect: 'steal', bonus: 15 });
    expect(rules()).toMatchObject({ base: 40, min: 10, max: 90, rare: 0.3 });
    expect(RemixWorld.rules!.battle!.stageLevel).toEqual(STAGE_LEVEL);
  });

  it('the chance: base + level - the enemy\'s level, plus the bonus, clamped', () => {
    const m = abilityBattle(2, [tame('ogre')], 5, 'R');
    const ogre = m.livingEnemies[0], level = ogre.data.level!;
    expect(level).toBe(STAGE_LEVEL[ogre.data.remixStage as 1]);
    expect(stealChance(rules(), level, ogre)).toBe(40);
    expect(stealChance(rules(), level + 7, ogre, 15)).toBe(62);
    expect(stealChance(rules(), level + 99, ogre)).toBe(90);
    expect(stealChance(rules(), 1, { ...ogre, data: { ...ogre.data, level: 60 } })).toBe(10);
  });

  it('the loot: the common item of the stage, the rare one 30 % of the time (ether from the undead and magical, phoenix down late)', () => {
    const m = abilityBattle(2, [tame('ogre')], 5, 'R');
    const foe = (more: object) => ({ ...m.livingEnemies[0], data: { ...m.livingEnemies[0].data, ...more } });
    expect(stealLoot(rules(), foe({ remixStage: 2, family: 'giant' }), () => 0.9)).toBe('potion');
    expect(stealLoot(rules(), foe({ remixStage: 5, family: 'giant' }), () => 0.9)).toBe('hi_potion');
    expect(stealLoot(rules(), foe({ remixStage: 2, family: 'giant' }), () => 0.1)).toBe('potion');
    expect(stealLoot(rules(), foe({ remixStage: 2, family: 'undead' }), () => 0.1)).toBe('ether');
    expect(stealLoot(rules(), foe({ remixStage: 7, family: 'giant' }), () => 0.1)).toBe('phoenix_down');
  });

  it('it strikes, and a success puts the item in the inventory at once; an enemy is robbed once; the rate is near the chance', () => {
    let tries = 0, got = 0;
    for (let seed = 1; seed <= 60; seed++) {
      const inventory = new Inventory();
      const m = abilityBattle(2, [tame('ogre')], seed, 'R', inventory);
      const a = turnOf(m, THF, steal('steal'));
      expect(a.abilityName).toBe('Steal');
      if (!a.missed) expect(a.damageEvents.length).toBeGreaterThan(0);
      tries++;
      if (!said(a, /^Stole /)) { expect(said(a, / could not steal\.$/)).toBe(true); expect(inventory.getAll()).toEqual([]); continue; }
      got++;
      expect(inventory.getAll().reduce((n, i) => n + i.quantity, 0)).toBe(1);
      expect(m.abilities.wasRobbed('enemy_0')).toBe(true);
      expect(m.abilities.turnsLeft(THF, 'steal')).toBe(3);
      for (let i = 0; i < 3; i++) turnOf(m, THF);
      expect(said(turnOf(m, THF, steal('steal')), /^Nothing to steal\.$/)).toBe(true);
      expect(inventory.getAll().reduce((n, i) => n + i.quantity, 0)).toBe(1);
    }
    expect(got / tries).toBeGreaterThan(0.25);
    expect(got / tries).toBeLessThan(0.6);
  });

  it('a boss gives nothing', () => {
    const inventory = new Inventory();
    const m = abilityBattle(4, [tame('lich')], 3, 'R', inventory);
    expect(m.livingEnemies[0].data.remixBoss).toBe(true);
    expect(said(turnOf(m, THF, steal('steal')), /^Nothing to steal\.$/)).toBe(true);
    expect(inventory.getAll()).toEqual([]);
  });
});
