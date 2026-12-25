import { describe, it, expect, beforeAll, beforeEach, vi } from 'vitest';
import { SaveManager, SAVE_VERSION } from '../../src/systems/SaveManager.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import type { CharacterSaveData, SaveData } from '../../src/types/index.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { saveKey } from '../../src/core/storageKeys.js';

beforeAll(loadRealRegistries);

const store: Record<string, string> = {};
vi.stubGlobal('localStorage', {
  getItem: (k: string) => store[k] ?? null,
  setItem: (k: string, v: string) => { store[k] = v; },
  removeItem: (k: string) => { delete store[k]; },
});

const noGear = { weapon: null, armor: null, shield: null, helmet: null };
const member = (name: string, classId: string, level: number, xp: number, spellCharges: number[],
  learnedSpells: CharacterSaveData['learnedSpells'] = []): CharacterSaveData =>
  ({ name, classId, level, xp, currentHp: 20, equipment: noGear, spellCharges, learnedSpells, statusEffects: [] });

/**
 * A save whose members carry more charges than their class table gives and levels behind their XP (the shape of a
 * save written before T4). Pass TD: saves of an earlier version no longer load, so it is written at the current
 * version; the clamping and the level recompute are the loader's rules for any save.
 */
const PRE_T4_SAVE: SaveData = {
  version: SAVE_VERSION,
  party: {
    gold: 321,
    members: [
      member('FGHTR', 'warrior', 5, 1700, [4, 2, 1, 0, 0, 0, 0, 0]),
      member('R.MAG', 'red_mage', 5, 1700, [4, 2, 1, 0, 0, 0, 0, 0], [{ spellId: 'fire', level: 1 }]),
      member('B.MAG', 'black_mage', 1, 5, [5, 0, 0, 0, 0, 0, 0, 0], [{ spellId: 'fire', level: 1 }]),
      member('W.MAG', 'white_mage', 1, 100, [1, 0, 0, 0, 0, 0, 0, 0], [{ spellId: 'cure', level: 1 }]),
    ],
  },
  inventory: [{ itemId: 'potion', quantity: 2 }],
  flags: {},
  currentMap: 'cornelia',
  playerPosition: { x: 3, y: 4 },
  playTime: 1234,
  saveDate: '2026-11-01T00:00:00.000Z',
  slotId: 0,
};

describe('T4 save rules (revision 16): a save with charges over the class table', () => {
  beforeEach(() => {
    for (const k of Object.keys(store)) delete store[k];
    store[saveKey(0)] = JSON.stringify(PRE_T4_SAVE);
  });

  it('R0 (S5): a save without a location summarises as Cornelia, with its members and gold', () => {
    const slot = SaveManager.getSaveSlots()[0]!;
    expect(slot.location).toBe('Cornelia');
    expect(slot.gold).toBe(321);
    expect(slot.members.map((m) => m.name)).toEqual(['FGHTR', 'R.MAG', 'B.MAG', 'W.MAG']);
    expect(slot.members[0]).toEqual({ name: 'FGHTR', classId: 'warrior', level: 5, currentHp: 20 });
  });

  it('loads without a version warning, on foot with no vehicles, and saves back as the current version', () => {
    const warn = vi.spyOn(console, 'warn');
    const loaded = SaveManager.load(0)!;
    expect(loaded).not.toBeNull();
    expect(warn).not.toHaveBeenCalledWith(expect.stringContaining('version'));
    expect(loaded.fieldMode).toBe('walking');
    expect(loaded.vehicles).toEqual([]);
    expect(SAVE_VERSION).toBe(6);
    SaveManager.save(1, loaded.party, new Inventory(), new GameFlags(), 'cornelia', { x: 0, y: 0 }, 0);
    expect(JSON.parse(store[saveKey(1)]).version).toBe(6);
    warn.mockRestore();
  });

  it('a Warrior\'s charges become 0; level and XP are kept', () => {
    const fighter = SaveManager.load(0)!.party.get(0)!;
    expect(fighter.level).toBe(5);
    expect(fighter.xp).toBe(1700);
    for (let l = 1; l <= 8; l++) expect(fighter.getSpellCharges(l)).toBe(0);
  });

  it('a mage\'s charges are clamped to the class table (Red Mage Lv5: [4,1])', () => {
    const red = SaveManager.load(0)!.party.get(1)!;
    expect(red.level).toBe(5);
    expect(red.xp).toBe(1700);
    expect([1, 2, 3].map((l) => red.getSpellCharges(l))).toEqual([4, 1, 0]);
  });

  it('a saved charge of 5 at Lv1 loads as 2 (NG-4)', () => {
    expect(SaveManager.load(0)!.party.get(2)!.getSpellCharges(1)).toBe(2);
  });

  it('charges below the new maximum are kept (spent charges stay spent)', () => {
    const white = SaveManager.load(0)!.party.get(3)!;
    expect(white.getSpellCharges(1)).toBe(1);
  });

  it('recomputes the level upward from XP (100 XP is Lv2 on the original\'s table)', () => {
    const white = SaveManager.load(0)!.party.get(3)!;
    expect(white.level).toBe(2);
    expect(white.xp).toBe(100);
  });

  it('never lowers a saved level whose XP is short of the original\'s table', () => {
    store[saveKey(0)] = JSON.stringify({
      ...PRE_T4_SAVE,
      party: { gold: 0, members: [member('FGHTR', 'warrior', 10, 10000, [0, 0, 0, 0, 0, 0, 0, 0])] },
    });
    const fighter = SaveManager.load(0)!.party.get(0)!;
    expect(fighter.level).toBe(10); // The original's Lv10 needs 11,116
    expect(fighter.xp).toBe(10000);
  });
});
