/**
 * Pass CG-1 (docs/CLASSIC_GAPS_PLAN.md 4): the NES original's status rules.
 * - Battle end (DIS `ConvertIBAilmentToOB`): only dead, stone and poison leave a battle, one of them, dead > stone >
 *   poison; sleep, paralysis, mute, dark and fear clear. A save loads by the same rule.
 * - MUTE blocks the Item command (MECH), consumables included.
 * - Hero recovery (DIS `Battle_PlayerTryUnstun` / `TryWakeup`): paralysis 25 % per turn; sleep wakes if
 *   rand(0..80) < max HP. Enemies keep the current-HP roll.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { BattleStateMachine } from '../../src/battle/BattleStateMachine.js';
import { StatusTracker, type StatusEffect } from '../../src/battle/StatusEffects.js';
import { startTurn, type TickSubject } from '../../src/battle/StatusTick.js';
import { canOpenItems } from '../../src/scenes/battle/BattleListMenus.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { testEnemy } from '../helpers/testUtils.js';

const hero = (): Character => new Character({ name: 'FGHTR', classData: ClassRegistry.getClass('warrior')!, level: 10 });
const all = (t: StatusTracker): StatusEffect[] => t.getAll().map((e) => e.effect).sort();

describe('CG-1: statuses at the end of a battle (NES)', () => {
  beforeAll(loadRealRegistries);

  it.each([
    [['sleep', 'stun', 'silence', 'blind', 'fear'], []],
    [['poison', 'sleep', 'blind'], ['poison']],
    [['stone', 'poison'], ['stone']],
    [['death', 'stone', 'poison', 'silence'], ['death']],
  ] as Array<[StatusEffect[], StatusEffect[]]>)('%j leaves the battle as %j', (before, after) => {
    const t = new StatusTracker();
    for (const s of before) t.apply(s);
    t.leaveBattle();
    expect(all(t)).toEqual(after);
  });

  it('a 0-HP member counts as dead: no stone or poison survives on it', () => {
    const t = new StatusTracker();
    t.apply('poison');
    t.apply('stone');
    t.leaveBattle(true);
    expect(all(t)).toEqual([]);
  });

  it('a mid-battle dispel (clearBattleState) leaves the ailments alone', () => {
    const a = hero();
    a.statusTracker.apply('sleep');
    a.statusTracker.apply('blind');
    a.clearBattleState();
    expect(all(a.statusTracker)).toEqual(['blind', 'sleep']);
  });

  it.each(['victory', 'escape'] as const)('a %s clears sleep, mute and dark from the party; poison stays', (end) => {
    const a = hero();
    const b = hero();
    a.statusTracker.apply('sleep');
    a.statusTracker.apply('poison');
    b.statusTracker.apply('silence');
    b.statusTracker.apply('blind');
    const enemy = testEnemy({ id: 'gob', name: 'Goblin', stats: { hp: 1, evade: 0, defense: 0 } });
    const bsm = new BattleStateMachine({ party: [a, b], enemies: [enemy], inventory: new Inventory() }, () => 0);
    bsm.startBattle();
    bsm.advanceFromIntro();
    bsm.submitCommand(end === 'victory' ? { type: 'fight', actorId: 'party_1', targetId: bsm.livingEnemies[0]?.id ?? "x" }
      : { type: 'run', actorId: 'party_1' });
    for (let i = 0; i < 5 && !bsm.isOver; i++) {
      bsm.executeRound();
      bsm.resolveRound();
      if (!bsm.isOver) bsm.submitCommand({ type: 'fight', actorId: 'party_1', targetId: bsm.livingEnemies[0]?.id ?? "x" });
    }
    expect(bsm.isOver, bsm.currentMessages.map((m) => m.text).join(' | ')).toBe(true);
    expect(all(a.statusTracker)).toEqual(['poison']);
    expect(all(b.statusTracker)).toEqual([]);
  });
});

describe('CG-1: MUTE blocks the Item command (NES)', () => {
  beforeAll(loadRealRegistries);

  it('a silenced hero cannot open Item; a Potion command for a silenced user does nothing but say so', () => {
    const a = hero();
    const bag = new Inventory();
    bag.add('potion', 3);
    expect(canOpenItems(bag, () => 0, a)).toBe(true);
    a.statusTracker.apply('silence');
    expect(canOpenItems(bag, () => 0, a)).toBe(false);
    a.currentHp = 10;
    const bsm = new BattleStateMachine({ party: [a], enemies: [testEnemy({ id: 'gob', name: 'Goblin' })], inventory: bag },
      () => 0.99);
    bsm.startBattle();
    bsm.advanceFromIntro();
    bsm.submitCommand({ type: 'item', actorId: 'party_0', itemId: 'potion', targetId: 'party_0' });
    bsm.executeRound();
    expect(bsm.currentMessages.map((m) => m.text)).toContain('FGHTR is silenced!');
    expect(bag.getQuantity('potion')).toBe(3);
  });
});

describe('CG-1: hero recovery rolls (NES)', () => {
  const subject = (status: StatusEffect, isParty: boolean, hp = 30, maxHp = 30): TickSubject => {
    const tracker = new StatusTracker();
    tracker.apply(status);
    let cur = hp;
    return { name: 'X', maxHp, tracker, fallText: 'fell!', isParty, getHp: () => cur, setHp: (v) => { cur = v; } };
  };

  it('a paralysed hero recovers with 25 %: rng 0.24 recovers, 0.25 does not', () => {
    const a = subject('stun', true);
    startTurn(a, () => 0.24, () => undefined);
    expect(a.tracker.has('stun')).toBe(false);
    const b = subject('stun', true);
    startTurn(b, () => 0.25, () => undefined);
    expect(b.tracker.has('stun')).toBe(true);
  });

  it('a sleeping hero wakes by max HP, not current HP: rand 80 wakes at max HP 81, not at 80', () => {
    const a = subject('sleep', true, 1, 81);
    startTurn(a, () => 80.5 / 81, () => undefined);
    expect(a.tracker.has('sleep')).toBe(false);
    const b = subject('sleep', true, 81, 80);
    startTurn(b, () => 80.5 / 81, () => undefined);
    expect(b.tracker.has('sleep')).toBe(true);
  });

  it('an enemy keeps the current-HP roll (D-CG2)', () => {
    const e = subject('stun', false, 1, 200);
    startTurn(e, () => 0.24, () => undefined);
    expect(e.tracker.has('stun')).toBe(true);
    const f = subject('sleep', false, 50, 200);
    startTurn(f, () => 0.5, () => undefined);   // rand 40 < 50 current HP
    expect(f.tracker.has('sleep')).toBe(false);
  });
});
