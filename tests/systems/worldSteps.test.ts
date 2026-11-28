/**
 * Pass S1 (docs/STEPS_FF1_PLAN.md 5.7, D-S7): a pre-S1 save moved onto S1-3's world (FF1's scale). The pre-S1 places
 * are `assets/data/pre-s1-sites.yaml` (the base's compiled overworld); the new world is the committed compile. The
 * interiors are small synthetic maps (a gate the save's flags shut, an NPC across a corridor).
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { validateMapData } from '../../src/core/schemaValidation.js';
import { isPreSteps, revalidateSteps, STEPS_SAVE_VERSION, type PreS1Sites, type StepsPlace } from '../../src/systems/worldSteps.js';
import { ACCEPTED_VERSIONS, SAVE_VERSION } from '../../src/systems/SaveManager.js';
import { NW_SAVE_VERSION, NW2_SAVE_VERSION } from '../../src/systems/worldReset.js';
import { revalidateNw2 } from '../../src/systems/worldRevalidate.js';
import type { MapData, ParkedVehicle } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

const world = validateMapData(parse(readFileSync('assets/maps/ai/overworld.yaml', 'utf-8')));
const sites = parse(readFileSync('assets/data/pre-s1-sites.yaml', 'utf-8')) as PreS1Sites;
const at = (e: string): [number, number] => world.entrances![e];

function save(p: Partial<StepsPlace> & { x: number; y: number }): StepsPlace {
  return { map: 'overworld', mode: 'walking', flags: new Set(), items: new Set(), vehicles: [], ...p };
}
const run = (s: StepsPlace, inside: MapData | null = null) => revalidateSteps(s, { overworld: world, sites, inside });

describe('worldSteps: versions', () => {
  it('S1 is version 6, appended to the accepted versions; v1-v5 are pre-S1, a fresh save is not', () => {
    expect(STEPS_SAVE_VERSION).toBe(NW2_SAVE_VERSION + 1);
    expect(SAVE_VERSION).toBe(STEPS_SAVE_VERSION);
    expect(ACCEPTED_VERSIONS).toEqual([1, 2, 3, NW_SAVE_VERSION, NW2_SAVE_VERSION, STEPS_SAVE_VERSION]);
    for (const v of [1, 2, 3, 4, 5]) expect(isPreSteps({ version: v })).toBe(true);
    expect(isPreSteps({ version: STEPS_SAVE_VERSION })).toBe(false);
  });
});

describe('worldSteps: a party on the world map goes to its nearest pre-S1 entrance, on foot', () => {
  it.each([['temple', 1, 1], ['a1_pravoka', -1, 0], ['elf_elfheim', 0, 1], ['fir_crescent', 2, 0]])(
    'beside the old %s (%i, %i off) -> its new arrival', (e, dx, dy) => {
      const [ox, oy] = sites.entrances[e as string];
      const r = run(save({ x: ox + (dx as number), y: oy + (dy as number), mode: 'ship' }));
      expect([r.x, r.y]).toEqual(at(e as string));
      expect(r.mode).toBe('walking');
      expect(r.changes.length).toBeGreaterThan(0);
    });

  it('the moved places differ from the pre-S1 ones (the table is the old world)', () => {
    expect(sites.entrances.a1_pravoka).not.toEqual(at('a1_pravoka'));
    expect(sites.entrances.fir_crescent).not.toEqual(at('fir_crescent'));
  });
});

describe('worldSteps: a party inside a map', () => {
  // a 7x3 room: entrance `arrival` at (1, 1), a gate at (3, 1) that needs ORDER, the far cell (5, 1)
  const room = (): MapData => {
    const collision = Array(21).fill(0).map((_, i) => (i < 7 || i >= 14 || i % 7 === 0 || i % 7 === 6 ? 1 : 0));
    return createMapData({ id: 'room', width: 7, height: 3, collision, entrances: { arrival: [1, 1] },
      keyItemGates: [{ id: 'g', x: 3, y: 1, requiredFlag: 'ORDER', message: 'Shut.', permanent: false }] } as Partial<MapData>);
  };

  it('a cell reachable from its entrance is kept', () => {
    const r = run(save({ map: 'room', x: 2, y: 1 }), room());
    expect([r.map, r.x, r.y]).toEqual(['room', 2, 1]);
    expect(r.changes).toEqual([]);
  });

  it('a cell cut off by a gate the save cannot open moves to `arrival`; with the flag it is kept', () => {
    expect([run(save({ map: 'room', x: 5, y: 1 }), room()).x]).toEqual([1]);
    expect(run(save({ map: 'room', x: 5, y: 1, flags: new Set(['ORDER']) }), room()).x).toBe(5);
  });

  it('a missing interior keeps the cell', () => {
    expect(run(save({ map: 'nowhere', x: 9, y: 9 })).x).toBe(9);
  });
});

describe('worldSteps: parked vehicles', () => {
  const ship = (x: number, y: number): ParkedVehicle => ({ type: 'ship', map: 'overworld', x, y });

  it('a ship by an old dock goes to the new dock of that id', () => {
    for (const id of ['a1_pravoka', 'elf_port', 'ert_melmond', 'fir_crescent']) {
      const [x, y] = sites.docks[id];
      const r = run(save({ map: 'cornelia', x: 1, y: 1, vehicles: [ship(x + 1, y)] }));
      const d = world.docks!.find((k) => k.id === id)!;
      expect(r.vehicles[0], id).toMatchObject({ type: 'ship', x: d.x, y: d.y });
    }
  });

  it('an airship goes to the landing spot nearest its nearest entrance\'s new arrival; a canoe is dropped', () => {
    const [ox, oy] = sites.entrances.ert_melmond;
    const r = run(save({ map: 'cornelia', x: 1, y: 1, vehicles: [{ type: 'airship', map: 'overworld', x: ox, y: oy },
      { type: 'canoe', map: 'overworld', x: ox, y: oy }] }));
    expect(r.vehicles).toHaveLength(1);
    const land = Object.values(world.spots!).filter((s) => s.kind === 'landing').map((s) => s.at);
    const v = r.vehicles[0] as { type: string; x: number; y: number };
    expect(v.type).toBe('airship');
    expect(land.some(([lx, ly]) => lx === v.x && ly === v.y)).toBe(true);
  });

  it('spot vehicles and other maps\' vehicles are kept as they are', () => {
    const v: ParkedVehicle[] = [{ type: 'ship', map: 'overworld', at: 'a1_s_pravoka_ship' }, { type: 'canoe', map: 'x', x: 1, y: 1 }];
    expect(run(save({ map: 'cornelia', x: 1, y: 1, vehicles: v })).vehicles).toEqual(v);
  });
});

describe('worldSteps: a v4 / v5 save through both passes', () => {
  it('a ship-owning party at sea by the old Melmond dock lands on the new world and passes the NW2 rules', () => {
    const [x, y] = sites.docks.ert_melmond;
    const s = save({ x, y, mode: 'ship', flags: new Set(['BIKKE_DEFEATED', 'CANAL_OPEN']), vehicles: [] });
    const r = run(s);
    const nw2 = revalidateNw2({ ...s, map: r.map, x: r.x, y: r.y, mode: r.mode,
      vehicles: r.vehicles.filter((v): v is { type: 'ship'; map: string; x: number; y: number } => 'x' in v) },
    { overworld: world, wayOut: null });
    expect(nw2.reset).toBe(false);
    expect([nw2.x, nw2.y]).toEqual(at('ert_melmond'));
  });
});
