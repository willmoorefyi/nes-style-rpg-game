/**
 * Pass CG-3 (docs/CLASSIC_GAPS_PLAN.md 6; the NES original, DIS bank_0C `DoPhysicalAttack`): an enemy's `attackStatus` touch
 * lands per connecting hit with chance max(1, 100 - magic defence) out of rand[0, 200] (200 never); a protected hero
 * (Ribbon, Aegis, ProRing, D-CG3) is missed; sleep / stun / stone cost the hero's turn; a death touch slays.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { BattleStateMachine } from '../../src/battle/BattleStateMachine.js';
import { applyAttackStatus, touchChance, touchLands } from '../../src/battle/attackStatus.js';
import type { EnemyData } from '../../src/types/index.js';
import type { AttackStatus } from '../../src/types/enemyRoster.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { testEnemy } from '../helpers/testUtils.js';

const hero = (...wear: string[]): Character => {
  const c = new Character({ name: 'FGHTR', classData: ClassRegistry.getClass('knight')!, level: 10 });
  for (const id of wear) {
    const it = ItemRegistry.getItem(id)!;
    expect(c.equip(it.slot ?? 'armor', it), id).not.toBe(false);
  }
  return c;
};
const toucher = (status: AttackStatus): EnemyData =>
  testEnemy({ id: 'tch', name: 'Toucher', attackStatus: [status], stats: { hp: 999, attack: 1, accuracy: 200 } });
const instance = (status: AttackStatus) => ({ data: toucher(status) }) as never;

describe('CG-3: enemy touch statuses (NES)', () => {
  beforeAll(loadRealRegistries);

  it('the chance: 100 - MDEF, never below 1', () => {
    expect(touchChance(0)).toBe(100);
    expect(touchChance(99)).toBe(1);
    expect(touchChance(120)).toBe(1);
  });

  it('a roll of 0..c lands, c+1.. does not, and 200 never', () => {
    expect(touchLands(40, () => 60 / 201)).toBe(true);    // roll 60 <= 60
    expect(touchLands(40, () => 61 / 201)).toBe(false);
    expect(touchLands(-200, () => 200.5 / 201)).toBe(false);
  });

  it('one roll per connecting hit, until it lands; none for no hit', () => {
    const rolls: number[] = [];
    const seq = [0.9, 0.9, 0.0];
    const rng = () => { rolls.push(1); return seq[rolls.length - 1]; };
    const h = hero();
    expect(applyAttackStatus(instance('poison'), h, 3, rng, () => undefined)).toEqual(['poison']);
    expect(rolls).toHaveLength(3);
    const h2 = hero();
    expect(applyAttackStatus(instance('poison'), h2, 0, () => 0, () => undefined)).toEqual([]);
  });

  it.each([['ribbon', 'stun'], ['ribbon', 'death'], ['aegis_shield', 'stone'], ['pro_ring', 'death']] as const)(
    'a %s wearer is missed by the %s touch', (item, status) => {
      expect(applyAttackStatus(instance(status), hero(item), 4, () => 0, () => undefined)).toEqual([]);
    });

  it('a death touch slays ("is slain!")', () => {
    const h = hero();
    const lines: string[] = [];
    applyAttackStatus(instance('death'), h, 1, () => 0, (t) => lines.push(t));
    expect(h.currentHp).toBe(0);
    expect(lines).toEqual(['FGHTR is slain!']);
  });

  it('in battle: a paralysing touch lands on a hit and the party is defeated when every member is stone', () => {
    const a = hero();
    const b = new BattleStateMachine({ party: [a], enemies: [toucher('stone')], inventory: new Inventory() }, () => 0);
    b.startBattle();
    b.advanceFromIntro();
    b.submitCommand({ type: 'fight', actorId: 'party_0', skip: true });
    for (let i = 0; i < 3 && !b.isOver; i++) {
      b.executeRound();
      b.resolveRound();
      if (!b.isOver) b.submitCommand({ type: 'fight', actorId: 'party_0', skip: true });
    }
    expect(a.statusTracker.has('stone')).toBe(true);
    expect(b.outcome).toBe('defeat');
  });
});
