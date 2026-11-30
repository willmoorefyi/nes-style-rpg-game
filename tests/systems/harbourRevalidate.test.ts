/**
 * PT3 R4 (docs/PLAYTEST_PT3_PLAN.md item 7, Rev 2 R4 "Saves"): no SAVE_VERSION bump for the harbours. A saved ship on
 * a cell a harbour turned into land or quay (a v6 save from before R4 holds its ship at a pass-S1 dock cell, and
 * a harbour paved some of those; every quay cell is checked) is moved by `worldRevalidate`'s rule 1 ("a parked ship off open water moves to the open dock in the
 * party's component"), here to the harbour's own canonical berth with the party at its town. On the compiled world.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { validateMapData } from '../../src/core/schemaValidation.js';
import { patchedTerrain } from '../../src/systems/fieldRules.js';
import { revalidateNw2, type SavePlace } from '../../src/systems/worldRevalidate.js';
import { TerrainType, type MapData } from '../../src/types/index.js';
import { dock, entrance, spot } from '../helpers/worldSpots.js';
import { loadWorldSource } from '../helpers/worldGrid.js';

const world: MapData = validateMapData(parse(readFileSync('assets/maps/ai/overworld.yaml', 'utf-8')));
const src = loadWorldSource();
const harbours = (src.world as { harbours?: { dock: string; quay: [number, number][] }[] }).harbours ?? [];
const FLAGS = ['BIKKE_DEFEATED', 'CANAL_OPEN', 'BRIDGE_BUILT'];
/** A town entrance by each harbour (the party stands there); the Frost Shore has no town, so its shore spot. */
const TOWN: Record<string, string> = { a1_pravoka: 'a1_pravoka', elf_port: 'elf_elfheim_east', ert_dwarf: 'ert_dwarf',
  ert_melmond: 'ert_melmond', fir_crescent: 'fir_crescent', fir_ice: 'spot:fir_s_ice_shore' };
const placeOf = (town: string) => (town.startsWith('spot:') ? spot(world, town.slice(5)) : entrance(world, town));
const save = (at: { x: number; y: number }, ship: { x: number; y: number }): SavePlace => ({
  map: 'overworld', x: at.x, y: at.y, mode: 'walking', flags: new Set(FLAGS), items: new Set(), vehicles:
    [{ type: 'ship', map: 'overworld', x: ship.x, y: ship.y }] });

describe('PT3 R4: a saved ship on a harbour quay moves to the open dock (worldRevalidate rule 1)', () => {
  it('every harbour is checked', () => {
    expect(Object.keys(TOWN).sort()).toEqual(harbours.map((h) => h.dock).sort());
  });

  for (const [id, town] of Object.entries(TOWN)) {
    it(`${id}: a ship on each quay cell moves to the harbour's canonical berth, the party at ${town}`, () => {
      const h = harbours.find((r) => r.dock === id);
      expect(h, id).toBeDefined();
      for (const [x, y] of h!.quay) {
        expect(patchedTerrain(world, x, y, new Set(FLAGS)), `quay (${x}, ${y})`).not.toBe(TerrainType.Water);
        const r = revalidateNw2(save(placeOf(town), { x, y }), { overworld: world, wayOut: null });
        expect(r.reset).toBe(false);
        expect(r.vehicles, `quay (${x}, ${y})`).toEqual([{ type: 'ship', map: 'overworld', ...dock(world, id) }]);
      }
    });
  }

  it('a ship parked at a non-canonical berth is valid and stays (open water)', () => {
    const d = (world.docks ?? []).find((k) => k.id === 'a1_pravoka')!;
    const [bx, by] = d.berths![0];
    const r = revalidateNw2(save(entrance(world, 'a1_pravoka'), { x: bx, y: by }), { overworld: world, wayOut: null });
    expect(r.vehicles).toEqual([{ type: 'ship', map: 'overworld', x: bx, y: by }]);
    expect(r.changes).toEqual([]);
  });
});
