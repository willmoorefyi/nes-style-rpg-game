/**
 * Debug spawns on the overworld (GAP-18; docs/WORLD_PLAN.md 1.5, W1-B; NW-1 and NW-5, docs/NATURAL_WORLD_PLAN.md
 * 5.2, 3.6.5): every `map: overworld` field scenario uses an entrance or a spot (`spot:`, a name of the map's
 * `spots`; the three act-1 spawns that used pass W's act-1 frame before NW-1), and its spawn is a walkable
 * cell of the compiled world.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { DebugScenario } from '../../src/systems/DebugScenarioLoader.js';
import { canEnter } from '../../src/systems/fieldRules.js';
import { validateMapData } from '../../src/core/schemaValidation.js';
import { entrance, spot } from '../helpers/worldSpots.js';

const scenarios = parse(readFileSync('assets/data/debug-scenarios.yaml', 'utf-8')) as DebugScenario[];
// WR: the wr_* seam scenarios start on the ship or in flight over open sea (docs/WORLD_WRAP_PLAN.md 6.3)
const onOverworld = scenarios.filter((s) => s.mode === 'field' && s.map === 'overworld' && !s.id.startsWith('wr_'));
const map = validateMapData(parse(readFileSync('assets/maps/ai/overworld.yaml', 'utf-8')));

describe('scenarioSpawns: overworld field scenarios', () => {
  it('exist, and each uses an entrance or a spot (no raw cell, no act-1 frame)', () => {
    expect(onOverworld.length).toBeGreaterThan(0);
    for (const s of onOverworld) {
      expect(s.entrance !== undefined || s.spot !== undefined, `${s.id}: an entrance or a spot`).toBe(true);
      expect(s.spawn, `${s.id}: no raw spawn`).toBeUndefined();
      expect((s as { frame?: unknown }).frame, `${s.id}: no frame`).toBeUndefined();
    }
  });

  it('the spot spawns are act 1\'s temple road, bridge and east, and (NW2) the Frost Shore, land spots of the world', () => {
    const spots = onOverworld.filter((s) => s.entrance === undefined).map((s) => [s.id, s.spot ?? '']).sort();
    expect(spots).toEqual([['cs_01_crypt', 'a1_s_crypt'], ['cs_03_causeway', 'a1_s_lighthouse'], ['cs_03_cove', 'a1_s_lighthouse'],
      ['cs_04_hollow', 'a1_s_hollow'], ['cs_06_moonwell', 'elf_s_moonwell'], ['cs_07_webwood', 'elf_s_webwood'],
      ['cs_08_gloam', 'elf_s_gloam'], ['cs_09_deepmine', 'ert_s_deepmine'], ['cs_11_mire', 'ert_s_mire'],
      ['cs_12_sandkeel', 'fir_s_sandkeel'], ['cs_13_mistwood', 'fir_s_mistwood'], ['cs_14_ember', 'fir_s_ember'], ['cs_15_frost', 'fir_s_frost'],
      ['cs_16_stormspire', 'ord_s_stormspire'], ['cs_17_eyrie', 'ord_s_eyrie'], ['cs_18_hermit', 'ord_s_hermit'],
      ['cs_20_oasis', 'wat_s_oasis'], ['cs_21_lagoon', 'wat_s_lagoon'], ['cs_22_cairnmoor', 'wnd_s_cairn_1'],
      ['cs_23_windworks', 'wnd_s_windworks'], ['cs_25_nocturne', 'wnd_s_nocturne'], ['cs_26_hrimfell', 'wat_s_hrimfell'],
      ['cs_27_barrens', 'wnd_s_barrens'], ['cs_28_millrace', 'ert_s_millrace'], ['r_ow_bridge', 'a1_s_bridge'], ['r_ow_east', 'a1_s_east'], ['r_ow_temple', 'a1_s_temple_road'],
      ['w_s16_shore', 'fir_s_ice_shore']]);   // + pass CS-1's .. CS-4's, CS-6's and CS-7's site doors
    for (const [, name] of spots) expect(map.spots?.[name]?.kind, name).toBe('land');
  });

  it('every spawn is walkable on the compiled world', () => {
    for (const s of onOverworld) {
      const { x, y } = s.entrance ? entrance(map, s.entrance) : spot(map, s.spot ?? '');
      const state = { flags: new Set(s.flags ?? []), items: new Set<string>(), mode: 'walking' as const, vehicles: [] };
      expect(canEnter(map, { x, y }, 'walking', state), `${s.id} at (${x}, ${y})`).toBe(true);
    }
  });
});
