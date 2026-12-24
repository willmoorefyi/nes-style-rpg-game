/**
 * PT3 R5 (docs/PLAYTEST_PT3_PLAN.md item 4; user ruling 2026-11-30): the sea rolls 6/256 per ship step, twice the original's
 * 3/256, so the Pravoka -> Elfheim voyage (133 sea steps) averages about 3.1 battles and is calm only about 1 time in
 * 25. Every `modes: [ship]` zone of the world source and of the compiled world carries encounterChance 6
 * (`layouts/world_balance.py` SHIP_CHANCE), every other zone and the map default the original's 10, and orig-travel.yaml's
 * world chances name the same figures.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

interface Zone { id: string; modes?: string[]; encounterChance?: number }
interface World { encounterChance?: number; encounterZones?: Zone[] }

const load = (path: string): World => parse(readFileSync(path, 'utf-8')) as World;
const isShip = (z: Zone): boolean => (z.modes ?? []).length === 1 && z.modes?.[0] === 'ship';

describe('PT3 R5: the sea rate is 6/256', () => {
  for (const path of ['assets-src/maps/overworld.yaml', 'assets/maps/ai/overworld.yaml']) {
    it(`${path}: every ship zone rolls 6, every other zone and the map 10`, () => {
      const w = load(path);
      const zones = w.encounterZones ?? [];
      expect(zones.filter(isShip).length).toBeGreaterThan(0);
      expect(zones.filter(isShip).filter((z) => z.encounterChance !== 6).map((z) => z.id)).toEqual([]);
      expect(zones.filter((z) => !isShip(z)).filter((z) => z.encounterChance !== 10).map((z) => z.id)).toEqual([]);
      expect(w.encounterChance).toBe(10);
    });
  }

  it("orig-travel.yaml's world chances: walking 10, canoe 10, ship 6", () => {
    const t = parse(readFileSync('assets/data/orig-travel.yaml', 'utf-8')) as { chances: { world: Record<string, number> } };
    expect(t.chances.world).toEqual({ walking: 10, canoe: 10, ship: 6 });
  });
});
