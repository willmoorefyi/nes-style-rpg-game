/**
 * Pass CG-1 (docs/CLASSIC_GAPS_PLAN.md 4): a save loads by the original's out-of-battle rule, so a save written while a member
 * was asleep, silenced or blind (possible before CG-1) loads clean; poison and stone stay.
 */
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { SaveManager } from '../../src/systems/SaveManager.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { Character } from '../../src/entities/Character.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { loadRealRegistries } from '../helpers/realData.js';

const store: Record<string, string> = {};
Object.defineProperty(globalThis, 'localStorage', {
  configurable: true,
  value: {
    getItem: (k: string) => store[k] ?? null,
    setItem: (k: string, v: string) => { store[k] = v; },
    removeItem: (k: string) => { delete store[k]; },
  },
});

beforeEach(() => { for (const k of Object.keys(store)) delete store[k]; });

describe('CG-1: a save loads by the NES out-of-battle rule', () => {
  beforeAll(loadRealRegistries);

  it('sleep, silence and blind are dropped on load; poison and stone stay', () => {
    const party = new PartyManager();
    const a = new Character({ name: 'A', classData: ClassRegistry.getClass('warrior')!, level: 5 });
    const b = new Character({ name: 'B', classData: ClassRegistry.getClass('thief')!, level: 5 });
    a.statusTracker.apply('sleep');
    a.statusTracker.apply('poison');
    b.statusTracker.apply('silence');
    b.statusTracker.apply('blind');
    b.statusTracker.apply('stone');
    party.add(a);
    party.add(b);
    SaveManager.save(0, party, new Inventory(), new GameFlags(), 'cornelia', { x: 1, y: 1 }, 0, 'Cornelia',
      { mode: 'walking', vehicles: [] });
    const loaded = SaveManager.load(0)!;
    const st = loaded.party.all.map((m) => m.statusTracker.getAll().map((e) => e.effect));
    expect(st).toEqual([['poison'], ['stone']]);
  });
});
