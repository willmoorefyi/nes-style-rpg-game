/**
 * PT3 R4 (docs/PLAYTEST_PT3_PLAN.md item 7, Rev 2 R4, Rev 2.1 "R4 berth invariant"): a harbour's berths.
 * - The field rules: `dockFor` matches a dock's canonical berth (x, y) or any of its `berths`; the ship lands from
 *   every berth onto a walkable 4-neighbour and is parked at the berth it left from; a bay cell that is no berth
 *   refuses the landing.
 * - On the compiled world, every dock lands from every berth, and the ship is parked there.
 * - The TypeScript twin of `world.py`'s `berths` line (`worldgen/gates_berths.py`) on the committed world source, the
 *   patches off and on: each berth in its canonical berth's ship component; every walkable 4-neighbour of each berth
 *   in the walking component of the canonical berth's land side, and no gate, transition or patch cell.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { TerrainType, type MapData, type VehicleState } from '../../src/types/index.js';
import { validateMapData } from '../../src/core/schemaValidation.js';
import { dockFor, fieldStep, patchedTerrain, terrainAllows, type FieldState } from '../../src/systems/fieldRules.js';
import { vehiclesAfterStep } from '../../src/systems/fieldRulesVehicles.js';
import { createMapData } from '../helpers/testUtils.js';
import { D4, WorldGrid, loadWorldSource, type WorldSource } from '../helpers/worldGrid.js';

const G = TerrainType.Grass;
const W = TerrainType.Water;
const ship = (vehicles: VehicleState[] = [], flags: string[] = []): FieldState =>
  ({ flags: new Set(flags), items: new Set(), mode: 'ship', vehicles });

describe('PT3 R4: the field rules read berths', () => {
  // y 0-1 sea, y 2 the quay; the dock's canonical berth (1, 1), its other berth (3, 1); (2, 1) is no berth
  const map = createMapData({ width: 5, height: 3, collision: [W, W, W, W, W, W, W, W, W, W, G, G, G, G, G],
    docks: [{ id: 'd', x: 1, y: 1, basin: 'aldi', berths: [[3, 1]] }] });

  it('dockFor matches the canonical berth and every other berth, not another bay cell', () => {
    expect(dockFor(map, { x: 1, y: 1 })?.id).toBe('d');
    expect(dockFor(map, { x: 3, y: 1 })?.id).toBe('d');
    expect(dockFor(map, { x: 2, y: 1 })).toBeNull();
    expect(dockFor(map, { x: 3, y: 0 })).toBeNull();
  });

  it('the ship lands from either berth and is parked at the berth it left from; never from another cell', () => {
    for (const x of [1, 3]) {
      const from = { x, y: 1 };
      const to = { x, y: 2 };
      expect(fieldStep(map, from, to, ship())).toMatchObject({ ok: true, mode: 'walking' });
      expect(vehiclesAfterStep([], map.id, 'ship', 'walking', from, to, false))
        .toEqual([{ type: 'ship', map: map.id, x, y: 1 }]);
    }
    expect(fieldStep(map, { x: 2, y: 1 }, { x: 2, y: 2 }, ship()).ok).toBe(false);
  });

  it('a dock without berths lands only from its canonical cell (the pre-R4 rule)', () => {
    const plain = createMapData({ width: 5, height: 3, collision: [W, W, W, W, W, W, W, W, W, W, G, G, G, G, G],
      docks: [{ id: 'd', x: 1, y: 1, basin: 'aldi' }] });
    expect(fieldStep(plain, { x: 1, y: 1 }, { x: 1, y: 2 }, ship()).ok).toBe(true);
    expect(fieldStep(plain, { x: 3, y: 1 }, { x: 3, y: 2 }, ship()).ok).toBe(false);
  });
});

const world: MapData = validateMapData(parse(readFileSync('assets/maps/ai/overworld.yaml', 'utf-8')));
const ALL = ['BIKKE_DEFEATED', 'CANAL_OPEN', 'BRIDGE_BUILT'];
const MIN_BERTHS: Record<string, number> = { fir_ice: 1 };   // Rev 2.1: the Frost Shore may have 1

describe('PT3 R4: on the compiled world every harbour lands from every berth', () => {
  for (const d of world.docks ?? []) {
    it(`${d.id}: at least ${MIN_BERTHS[d.id] ?? 2} berths, each lands on a walkable neighbour and parks there`, () => {
      const all = [[d.x, d.y] as [number, number], ...(d.berths ?? [])];
      expect(all.length).toBeGreaterThanOrEqual(MIN_BERTHS[d.id] ?? 2);
      for (const [x, y] of all) {
        const shore = D4.map(([dx, dy]) => ({ x: x + dx, y: y + dy }))
          .filter((c) => terrainAllows('walking', patchedTerrain(world, c.x, c.y, new Set(ALL))));
        expect(shore.length, `berth (${x}, ${y}) has a shore`).toBeGreaterThan(0);
        for (const to of shore) {
          expect(fieldStep(world, { x, y }, to, ship([], ALL)).mode, `(${x}, ${y}) -> (${to.x}, ${to.y})`).toBe('walking');
        }
        expect(vehiclesAfterStep([], world.id, 'ship', 'walking', { x, y }, shore[0], false))
          .toEqual([{ type: 'ship', map: world.id, x, y }]);
      }
    });
  }
});

/** 4-connected labels of `pass` (0 = not passable). */
function label(g: WorldGrid, pass: (x: number, y: number) => boolean): Int32Array {
  const lab = new Int32Array(g.w * g.h);
  let n = 0;
  for (let y0 = 0; y0 < g.h; y0++) {
    for (let x0 = 0; x0 < g.w; x0++) {
      if (lab[y0 * g.w + x0] || !pass(x0, y0)) continue;
      lab[y0 * g.w + x0] = ++n;
      const stack = [[x0, y0]];
      while (stack.length) {
        const [x, y] = stack.pop() as number[];
        for (const [dx, dy] of D4) {
          const nx = x + dx;
          const ny = y + dy;
          if (nx < 0 || ny < 0 || nx >= g.w || ny >= g.h || lab[ny * g.w + nx] || !pass(nx, ny)) continue;
          lab[ny * g.w + nx] = n;
          stack.push([nx, ny]);
        }
      }
    }
  }
  return lab;
}

/** The berth invariant's failures on the source's ground with the patches set (`gates_berths._check`). */
export function berthFailures(src: Pick<WorldSource, 'docks' | 'transitions' | 'keyItemGates' | 'patches'>,
  g: WorldGrid): string[] {
  const sea = label(g, g.water);
  const land = label(g, g.walk);
  const at = (lab: Int32Array, x: number, y: number): number => lab[y * g.w + x];
  const banned = new Set([...src.transitions.map((t) => `${t.x},${t.y}`),
    ...(src.keyItemGates ?? []).map((k) => `${k.x},${k.y}`),
    ...(src.patches ?? []).flatMap((p) => p.cells.map(([x, y]) => `${x},${y}`))]);
  const out: string[] = [];
  for (const d of src.docks ?? []) {
    const side = new Set(D4.map(([dx, dy]) => [d.x + dx, d.y + dy]).filter(([x, y]) => g.walk(x, y))
      .map(([x, y]) => at(land, x, y)));
    if (side.size !== 1) { out.push(`${d.id}: ${side.size} land sides`); continue; }
    for (const [x, y] of [[d.x, d.y], ...(d.berths ?? [])]) {
      if (!g.water(x, y) || at(sea, x, y) !== at(sea, d.x, d.y)) { out.push(`${d.id} (${x},${y}): ship component`); continue; }
      for (const [dx, dy] of D4) {
        const q = [x + dx, y + dy];
        if (!g.walk(q[0], q[1])) continue;
        if (!side.has(at(land, q[0], q[1]))) out.push(`${d.id} (${x},${y}) faces ${q}: another walking component`);
        else if (banned.has(`${q[0]},${q[1]}`)) out.push(`${d.id} (${x},${y}) faces ${q}: a gate, transition or patch`);
      }
    }
  }
  return out;
}

describe('PT3 Rev 2.1: the berth invariant (the TS twin of the `berths` line)', () => {
  const src = loadWorldSource();

  it('every dock of the source has berths', () => {
    for (const d of src.docks ?? []) {
      expect(1 + (d.berths ?? []).length, d.id).toBeGreaterThanOrEqual(MIN_BERTHS[d.id] ?? 2);
    }
  });

  for (const on of [false, true]) {
    it(`holds with the patches ${on ? 'on' : 'off'}`, () => {
      expect(berthFailures(src, WorldGrid.of(src, { bridge: on, canal: on }))).toEqual([]);
    });
  }

  it('fails on a berth facing another walking component (a mutated source)', () => {
    const rows = ['ooooooo', 'ooooooo', '..ooo..'];
    const g = new WorldGrid(rows.map((r) => [...r]));
    const docks = [{ id: 'd', x: 1, y: 1, basin: 'aldi', berths: [[5, 1]] as [number, number][] }];
    expect(berthFailures({ docks, transitions: [], keyItemGates: [], patches: [] }, g).length).toBeGreaterThan(0);
    expect(berthFailures({ docks: [{ ...docks[0], berths: [[0, 1]] }], transitions: [], keyItemGates: [], patches: [] },
      g)).toEqual([]);
  });
});
