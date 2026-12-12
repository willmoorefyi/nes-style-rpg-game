/**
 * CS-L330 (classic playtest 2026-12-12, rule 47; docs/CLASSIC_SITES_PLAN.md "Classic playtest fix (2026-12-12)"):
 * the canoe floats only on the world map. Pools, channels, lakes and the Marsh Cave's black water inside a dungeon,
 * town or interior are scenery: a party holding the canoe steps onto them nowhere but `overworld` (or a dev fixture
 * that stands in for it with `canoe: true`, test-dock). The world map's rivers keep the canoe.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { parse } from 'yaml';
import { TerrainType, type MapData } from '../../src/types/index.js';
import { modeAfterStep, patchedTerrain, terrainAllows, type FieldState } from '../../src/systems/fieldRules.js';
import { canoeAllowedOn, vehicleTerrainAllows } from '../../src/systems/fieldRulesVehicles.js';
import { bankHintFor } from '../../src/scenes/exploration/FieldBankHint.js';
import type { Game } from '../../src/core/Game.js';
import type { PlayerController } from '../../src/entities/PlayerController.js';

const DIR = 'assets/maps/ai';
const load = (id: string): MapData => parse(readFileSync(`${DIR}/${id}.yaml`, 'utf-8')) as MapData;
const canoe = (flags: string[] = []): FieldState =>
  ({ flags: new Set(flags), items: new Set(['canoe']), mode: 'walking', vehicles: [] });

/** Every walking step from a walkable cell onto a River or Lake cell of the map (patches as compiled, flags off). */
function launches(map: MapData, flags: string[] = []): { from: { x: number; y: number }; to: { x: number; y: number } }[] {
  const f = new Set(flags);
  const out: { from: { x: number; y: number }; to: { x: number; y: number } }[] = [];
  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      if (!vehicleTerrainAllows('canoe', patchedTerrain(map, x, y, f))) continue;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const from = { x: x + dx, y: y + dy };
        if (from.x < 0 || from.y < 0 || from.x >= map.width || from.y >= map.height) continue;
        if (terrainAllows('walking', patchedTerrain(map, from.x, from.y, f))) out.push({ from, to: { x, y } });
      }
    }
  }
  return out;
}

describe('CS-L330: the canoe only on the world map', () => {
  it('canoeAllowedOn: the world map yes (unless noCanoe), a canoe: true stand-in yes, every other map no', () => {
    expect(canoeAllowedOn({ id: 'overworld' })).toBe(true);
    expect(canoeAllowedOn({ id: 'overworld', noCanoe: true })).toBe(false);
    expect(canoeAllowedOn({ id: 'test-dock', canoe: true })).toBe(true);
    for (const id of ['marsh-cave-b1', 'sea-shrine-b3', 'gaia', 'caravan-camp', 'cornelia']) {
      expect(canoeAllowedOn({ id }), id).toBe(false);
    }
  });

  it('the world map: a party with the canoe launches onto its rivers', () => {
    const world = load('overworld');
    const steps = launches(world);
    expect(steps.length).toBeGreaterThan(50);
    expect(steps.filter((s) => modeAfterStep(world, s.from, s.to, canoe()) === 'canoe').length).toBe(steps.length);
  });

  it('the Marsh Cave: its black water refuses the canoe (and still refuses a walking party)', () => {
    const marsh = load('marsh-cave-b1');
    expect(patchedTerrain(marsh, 44, 6, new Set())).toBe(TerrainType.Lake);
    expect(modeAfterStep(marsh, { x: 43, y: 6 }, { x: 44, y: 6 }, canoe())).toBeNull();
  });

  it('every compiled map but the world: no step from land onto River or Lake takes the canoe', () => {
    const ids = readdirSync(DIR).filter((f) => f.endsWith('.yaml') && f !== 'index.yaml' && f !== 'overworld.yaml')
      .map((f) => f.replace(/\.yaml$/, ''));
    const bad: string[] = [];
    let water = 0;
    for (const id of ids) {
      const map = load(id);
      if (!Array.isArray(map.collision)) continue;
      const flags = (map.patches ?? []).map((p) => p.flag);   // every patch set too: drained or flooded channels
      for (const fl of [[], flags]) {
        for (const s of launches(map, fl)) {
          water++;
          if (modeAfterStep(map, s.from, s.to, canoe(fl)) === 'canoe') bad.push(`${id} (${s.to.x}, ${s.to.y})`);
        }
      }
    }
    expect(water).toBeGreaterThan(100);   // the maps do have pools (the Marsh Cave, the Sea Shrine, the sites ...)
    expect(bad.slice(0, 10)).toEqual([]);
  });

  it('no "a boat would cross it" line off the world map (P3-11\'s bank hint)', () => {
    const marsh = load('marsh-cave-b1');
    const game = { input: { isJustPressed: (a: string) => a === 'right' }, gameFlags: { getAll: () => ({}) } };
    const player = { isMoving: false, gridX: 43, gridY: 6 };
    const walking: FieldState = { flags: new Set(), items: new Set(), mode: 'walking', vehicles: [] };
    expect(bankHintFor(game as unknown as Game, marsh, player as unknown as PlayerController, walking)).toBeNull();
  });
});
