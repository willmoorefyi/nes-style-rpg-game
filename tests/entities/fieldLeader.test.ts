import { describe, it, expect, beforeAll } from 'vitest';
import { Character } from '../../src/entities/Character.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { fieldLeadMember, leaderClassId } from '../../src/scenes/exploration/FieldPlayer.js';
import { captureBattleSnapshot, restoreBattleSnapshot, type RetryState } from '../../src/systems/BattleRetry.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { loadRealRegistries } from '../helpers/realData.js';

beforeAll(loadRealRegistries);

/** A party of four: A warrior, B thief, C white mage, D black mage. */
function four(): PartyManager {
  const party = new PartyManager();
  for (const [name, cls] of [['A', 'warrior'], ['B', 'thief'], ['C', 'white_mage'], ['D', 'black_mage']]) {
    party.add(new Character({ name, classData: ClassRegistry.getClass(cls)! }));
  }
  return party;
}

describe('QOL leader: the chosen field leader (model)', () => {
  it('none chosen by default: the first living member leads, as before', () => {
    const party = four();
    expect(party.fieldLeader).toBeNull();
    expect(leaderClassId({ party })).toBe('warrior');
  });

  it('choosing a member makes them lead without moving them', () => {
    const party = four();
    expect(party.setFieldLeader(2)).toBe(true);
    expect(party.fieldLeader?.name).toBe('C');
    expect(party.all.map((c) => c.name)).toEqual(['A', 'B', 'C', 'D']);
    expect(leaderClassId({ party })).toBe('white_mage');
  });

  it('a reorder keeps the chosen hero as the leader', () => {
    const party = four();
    party.setFieldLeader(2);
    party.swap(2, 0);
    party.swap(1, 3);
    expect(party.all.map((c) => c.name)).toEqual(['C', 'D', 'A', 'B']);
    expect(party.fieldLeader?.name).toBe('C');
    party.swap(0, 3);
    expect(party.fieldLeader?.name).toBe('C');
    expect(leaderClassId({ party })).toBe('white_mage');
  });

  it('a fallen chosen leader falls back to the first living member', () => {
    const party = four();
    party.setFieldLeader(3);
    party.get(3)!.currentHp = 0;
    expect(fieldLeadMember(party)?.name).toBe('A');
    party.get(0)!.currentHp = 0;
    expect(leaderClassId({ party })).toBe('thief');
    party.get(3)!.currentHp = 5;                 // raised: leads again
    expect(leaderClassId({ party })).toBe('black_mage');
  });

  it('a stoned chosen leader falls back too', () => {
    const party = four();
    party.setFieldLeader(1);
    party.get(1)!.statusTracker.apply('stone');
    expect(leaderClassId({ party })).toBe('warrior');
  });

  it('an index off the party clears the choice; removing the leader clears it', () => {
    const party = four();
    party.setFieldLeader(1);
    expect(party.setFieldLeader(9)).toBe(false);
    expect(party.fieldLeader).toBeNull();
    party.setFieldLeader(1);
    party.remove(1);
    expect(party.fieldLeader).toBeNull();
  });

  it('JSON round trip keeps the leader by slot; a JSON without it has none', () => {
    const party = four();
    party.setFieldLeader(2);
    party.swap(2, 3);
    const json = party.toJSON() as { fieldLeader?: number };
    expect(json.fieldLeader).toBe(3);
    expect(PartyManager.fromJSON(structuredClone(json) as never).fieldLeader?.name).toBe('C');
    const none = four().toJSON() as Record<string, unknown>;
    expect('fieldLeader' in none).toBe(false);
    expect(PartyManager.fromJSON(none as never).fieldLeader).toBeNull();
  });

  it('a bad saved index loads with none chosen', () => {
    const json = four().toJSON() as { fieldLeader?: number };
    json.fieldLeader = 7;
    expect(PartyManager.fromJSON(json as never).fieldLeader).toBeNull();
    json.fieldLeader = 1.5;
    expect(PartyManager.fromJSON(json as never).fieldLeader).toBeNull();
  });

  it('the battle retry snapshot keeps the chosen leader', () => {
    const party = four();
    party.setFieldLeader(3);
    const s: RetryState = {
      party, inventory: new Inventory(), gameFlags: new GameFlags(), currentMapId: 'overworld',
      playerPosition: { x: 1, y: 1 }, playTime: 0, pendingEntrance: null,
      restoreState(d) { s.party = d.party; },
    };
    const snap = captureBattleSnapshot(s, { enemyIds: ['goblin'] })!;
    s.party.setFieldLeader(0);
    restoreBattleSnapshot(s, snap);
    expect(s.party).not.toBe(party);
    expect(s.party.fieldLeader?.name).toBe('D');
  });
});
