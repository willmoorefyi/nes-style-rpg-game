/**
 * Classic playtest fix (CS-L344, rule 46): a quick exit after each crystal is lit. On the four fiend floors a pad
 * appears by the altar once the crystal's flag is set (a patch on that flag, its glow on it too), and stepping on it
 * warps the party (`effect: warp`) out to the floor's own `exit`, the dungeon's world entrance. Before the flag the
 * cells are plain floor with no warp; and the pad lies beyond the fiend: with the boss's cell shut, no pad cell is
 * reachable from the arrival, so it can never open a way round the fight (the verifier's no-skip proof agrees).
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { MapData } from '../../src/types/index.js';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { WalkingMode } from '../../src/entities/WalkingMode.js';
import { transitionOpen, type FieldState } from '../../src/systems/fieldRules.js';

const FLOORS: [string, string][] = [
  ['cavern-earth-b5', 'EARTH_CRYSTAL_LIT'], ['gurgu-b5', 'FIRE_CRYSTAL_LIT'],
  ['sea-shrine-b5', 'WATER_CRYSTAL_LIT'], ['sky-castle-5f', 'WIND_CRYSTAL_LIT'],
];
const read = (id: string): MapData => parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as MapData;
const state = (flags: string[]): FieldState => ({ flags: new Set(flags), items: new Set(), vehicles: [], mode: 'walking' });
const key = (x: number, y: number): string => `${x},${y}`;

/** The cells reachable on foot from `from` with `flags` set, never entering `shut`. */
function reach(map: MapData, from: [number, number], flags: string[], shut: Set<string>): Set<string> {
  const cm = new CollisionMap(map, (f) => flags.includes(f));
  const walk = new WalkingMode();
  const seen = new Set([key(...from)]);
  const q = [from];
  while (q.length) {
    const [x, y] = q.shift()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const k = key(x + dx, y + dy);
      if (seen.has(k) || shut.has(k) || !cm.isWalkable(x + dx, y + dy, walk)) continue;
      seen.add(k);
      q.push([x + dx, y + dy]);
    }
  }
  return seen;
}

describe('CS-L344: a quick exit by each lit crystal', () => {
  for (const [id, flag] of FLOORS) {
    it(`${id}: the pad appears on ${flag}, warps out to the floor's exit, and lies beyond the fiend`, () => {
      const map = read(id);
      const patch = (map.patches ?? []).find((p) => p.id === `${id}_exit_pad`)!;
      expect(patch, 'the exit pad patch').toBeDefined();
      expect(patch.flag).toBe(flag);
      const cells = patch.cells.map(([x, y]) => key(x, y));
      const pads = map.transitions.filter((t) => cells.includes(key(t.x, t.y)));
      expect(pads).toHaveLength(cells.length);
      for (const t of pads) {
        expect([t.targetMap, t.targetEntrance, t.effect]).toEqual([map.exit!.map, map.exit!.entrance, 'warp']);
        expect(transitionOpen(t, state([]))).toBe(false);
        expect(transitionOpen(t, state([flag]))).toBe(true);
      }
      expect((map.ambient ?? []).some((a) => a.kind === 'flame' && a.requiredFlag === flag)).toBe(true);
      const boss = (map.scriptedEncounters ?? []).find((e) => e.isBoss)!;
      const arrival = map.entrances!.arrival as unknown as [number, number];
      const before = reach(map, [arrival[0], arrival[1]], [], new Set([key(boss.x, boss.y)]));
      expect(cells.some((c) => before.has(c)), 'a pad cell this side of the fiend').toBe(false);
      const after = reach(map, [arrival[0], arrival[1]], [flag, boss.flag], new Set());
      expect(cells.every((c) => after.has(c)), 'every pad cell walkable once the crystal is lit').toBe(true);
    });
  }
});
