/**
 * QOL leader: the chosen field leader is saved as an optional `party.fieldLeader` slot (no SAVE_VERSION change); a
 * save without it (every save before QOL leader) loads with none chosen, so the first living member leads.
 */
import { describe, it, expect, beforeAll, beforeEach } from 'vitest';
import { SaveManager, SAVE_VERSION } from '../../src/systems/SaveManager.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { leaderClassId } from '../../src/scenes/exploration/FieldPlayer.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { saveKey } from '../../src/core/storageKeys.js';

const store: Record<string, string> = {};
Object.defineProperty(globalThis, 'localStorage', {
  configurable: true,
  value: {
    getItem: (k: string) => store[k] ?? null,
    setItem: (k: string, v: string) => { store[k] = v; },
    removeItem: (k: string) => { delete store[k]; },
  },
});

beforeAll(loadRealRegistries);
beforeEach(() => { for (const k of Object.keys(store)) delete store[k]; });

function four(): PartyManager {
  const party = new PartyManager();
  for (const [name, cls] of [['A', 'warrior'], ['B', 'thief'], ['C', 'white_mage'], ['D', 'black_mage']]) {
    party.add(new Character({ name, classData: ClassRegistry.getClass(cls)! }));
  }
  return party;
}

const save = (slot: number, party: PartyManager): boolean =>
  SaveManager.save(slot, party, new Inventory(), new GameFlags(), 'cornelia', { x: 1, y: 1 }, 0, 'Cornelia');

describe('QOL leader: the save', () => {
  it('round trip: the chosen leader comes back as the same hero, in the same order', () => {
    const party = four();
    party.setFieldLeader(1);
    party.swap(0, 1);                                  // B now first, still the chosen leader
    party.swap(0, 3);                                  // B moves to slot 3
    expect(save(0, party)).toBe(true);
    const raw = JSON.parse(store[saveKey(0)]);
    expect(raw.version).toBe(SAVE_VERSION);            // no version change
    expect(raw.party.fieldLeader).toBe(3);
    const loaded = SaveManager.load(0)!;
    expect(loaded.party.all.map((c) => c.name)).toEqual(['D', 'A', 'C', 'B']);
    expect(loaded.party.fieldLeader?.name).toBe('B');
    expect(leaderClassId({ party: loaded.party })).toBe('thief');
  });

  it('a save without the field (older saves) loads with none chosen: the first living member leads', () => {
    expect(save(1, four())).toBe(true);
    const raw = JSON.parse(store[saveKey(1)]);
    expect('fieldLeader' in raw.party).toBe(false);
    const loaded = SaveManager.load(1)!;
    expect(loaded.party.fieldLeader).toBeNull();
    expect(leaderClassId({ party: loaded.party })).toBe('warrior');
  });

  it('Game: a load restores the chosen leader; a new game (resetState) starts with none', async () => {
    const { Game } = await import('../../src/core/Game.js');
    const game = new Game();
    const party = four();
    party.setFieldLeader(2);
    save(2, party);
    game.restoreState(SaveManager.load(2)!);
    expect(game.party.fieldLeader?.name).toBe('C');
    game.resetState();
    expect(game.party.fieldLeader).toBeNull();
  });
});
