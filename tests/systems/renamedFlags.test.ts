/**
 * CS-L373: the Waterfall guardian's flag was renamed from the local WAT_O_FALLS_GUARD to S21's grant
 * WATERFALL_GUARD_DEFEATED. A save made after the fight under the old name loads with the new flag, so the fight
 * does not start again.
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { RENAMED_FLAGS, renameFlags } from '../../src/systems/renamedFlags.js';
import { SaveManager, SAVE_VERSION } from '../../src/systems/SaveManager.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { isKnownFlag } from '../../src/core/GameFlags.js';
import type { SaveData } from '../../src/types/index.js';

const store: Record<string, string> = {};
Object.defineProperty(globalThis, 'localStorage', {
  configurable: true,
  value: {
    getItem: (k: string) => store[k] ?? null,
    setItem: (k: string, v: string) => { store[k] = v; },
    removeItem: (k: string) => { delete store[k]; },
  },
});

function save(flags: Record<string, boolean | number | string>): void {
  const data: SaveData = {
    version: SAVE_VERSION, party: new PartyManager().toJSON() as SaveData['party'], inventory: new Inventory().toJSON(),
    flags, currentMap: 'waterfall-cave', playerPosition: { x: 4, y: 7 }, playTime: 5,
    saveDate: '2026-12-12T00:00:00.000Z', slotId: 0, mode: 'walking', vehicles: [], location: 'Waterfall',
  };
  store.ff1_save_0 = JSON.stringify(data);
}

beforeEach(() => { for (const k of Object.keys(store)) delete store[k]; });

describe('renamedFlags (CS-L373)', () => {
  it('maps the old guardian flag to S21\'s grant, a known story flag', () => {
    expect(RENAMED_FLAGS.WAT_O_FALLS_GUARD).toBe('WATERFALL_GUARD_DEFEATED');
    for (const to of Object.values(RENAMED_FLAGS)) expect(isKnownFlag(to)).toBe(true);
  });

  it('renames the old id, keeps other flags, and leaves a record without old ids untouched', () => {
    expect(renameFlags({ WAT_O_FALLS_GUARD: true, CANOE_GIVEN: true })).toEqual({ WATERFALL_GUARD_DEFEATED: true, CANOE_GIVEN: true });
    const plain = { CANOE_GIVEN: true };
    expect(renameFlags(plain)).toBe(plain);
    expect(renameFlags({ WAT_O_FALLS_GUARD: true, WATERFALL_GUARD_DEFEATED: 2 })).toEqual({ WATERFALL_GUARD_DEFEATED: 2 });
  });

  it('a save holding the old flag loads with the new one', () => {
    save({ WAT_O_FALLS_GUARD: true, AIRSHIP_RAISED: true });
    const loaded = SaveManager.load(0)!;
    expect(loaded.flags.has('WATERFALL_GUARD_DEFEATED')).toBe(true);
    expect(loaded.flags.has('WAT_O_FALLS_GUARD')).toBe(false);
    expect(loaded.flags.has('AIRSHIP_RAISED')).toBe(true);
  });

  it('the guardian fight on waterfall-cave is keyed by the new flag, so a renamed save skips it', () => {
    const f = 'assets/maps/ai/waterfall-cave.yaml';
    expect(existsSync(f)).toBe(true);
    const map = parse(readFileSync(f, 'utf-8')) as { scriptedEncounters?: { flag: string }[] };
    const flags = (map.scriptedEncounters ?? []).map((e) => e.flag);
    expect(flags).toContain('WATERFALL_GUARD_DEFEATED');
    expect(flags).not.toContain('WAT_O_FALLS_GUARD');
  });
});
