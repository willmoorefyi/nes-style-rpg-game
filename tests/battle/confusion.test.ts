/**
 * Pass CG-9 (docs/CLASSIC_GAPS_PLAN.md 10; the NES original, facts §3): CONF confuses enemies (black L4, accuracy 64). A
 * confused enemy recovers with 25 % on its turn; otherwise it casts FIRE on a random monster of its own side, itself
 * included. Sleep and paralysis are checked first. Confusion ends with the battle; the last enemy felling itself ends
 * the battle at once (the NES hang is not copied, D-CG13).
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { BattleStateMachine } from '../../src/battle/BattleStateMachine.js';
import { confusedTurn, CONFUSE_RECOVERY } from '../../src/battle/confusion.js';
import type { SpellData } from '../../src/types/index.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { testEnemy } from '../helpers/testUtils.js';

const SPELLS = parse(readFileSync('assets/data/spells.yaml', 'utf-8')) as SpellData[];

function battle(n: number, hp = 999): { b: BattleStateMachine; hero: Character } {
  const hero = new Character({ name: 'BLM', classData: ClassRegistry.getClass('black_mage')!, level: 20 });
  const enemies = Array.from({ length: n }, () => testEnemy({ id: 'gob', name: 'Goblin', stats: { hp } }));
  const b = new BattleStateMachine({ party: [hero], enemies, spells: SPELLS, inventory: new Inventory() }, () => 0.5);
  b.startBattle();
  b.advanceFromIntro();
  return { b, hero };
}

describe('CG-9: CONF and confusion (NES)', () => {
  beforeAll(loadRealRegistries);

  it('CONF is black L4, accuracy 64, and confuses', () => {
    const conf = SPELLS.find((s) => s.id === 'conf')!;
    expect([conf.type, conf.level, conf.accuracy, conf.effect]).toEqual(['black', 4, 64, 'status_confuse']);
  });

  it('recovery at 25 %: rng 0.24 recovers, 0.25 stays confused', () => {
    const { b } = battle(2);
    const e = b.livingEnemies[0];
    e.status.apply('confuse');
    expect(confusedTurn(e, b.livingEnemies, () => 0.24)).toEqual({ recovered: true });
    expect(e.status.has('confuse')).toBe(false);
    e.status.apply('confuse');
    const t = confusedTurn(e, b.livingEnemies, () => CONFUSE_RECOVERY);
    expect(t.recovered).toBe(false);
  });

  it('the FIRE target is one of its own side, itself included', () => {
    const { b } = battle(3);
    const e = b.livingEnemies[0];
    e.status.apply('confuse');
    const targets = new Set<string>();
    for (let i = 0; i < 20; i++) {
      const seq = [0.9, i / 20];
      let k = 0;
      const t = confusedTurn(e, b.livingEnemies, () => seq[k++]);
      if (!t.recovered && t.targetId) targets.add(t.targetId);
      e.status.apply('confuse');
    }
    expect([...targets].sort()).toEqual(b.livingEnemies.map((x) => x.id).sort());
  });

  it('in battle: a confused enemy burns its own kind with FIRE', () => {
    const { b, hero } = battle(2);
    for (const e of b.livingEnemies) e.status.apply('confuse');
    b.submitCommand({ type: 'fight', actorId: 'party_0', skip: true });
    b.executeRound();
    const text = b.currentMessages.map((m) => m.text).join(' | ');
    expect(text).toMatch(/Goblin( [A-Z])? casts FIRE/);
    expect(hero.currentHp).toBe(hero.maxHp);
  });

  it('the last enemy felling itself ends the battle at once', () => {
    const { b } = battle(1, 1);
    b.livingEnemies[0].status.apply('confuse');
    b.submitCommand({ type: 'fight', actorId: 'party_0', skip: true });
    b.executeRound();
    b.resolveRound();
    expect(b.outcome).toBe('victory');
  });

  it('confusion ends with the battle', () => {
    const { b } = battle(1);
    const e = b.livingEnemies[0];
    e.status.apply('confuse');
    e.status.leaveBattle();
    expect(e.status.has('confuse')).toBe(false);
  });
});
