/**
 * Playtest fix 3 (CS-L152): "modify the lowest level to use that cool looking new bridge to cross over a chasm to get
 * to the final treasure room instead of the narrow passageway". The Deepmine B4's Heart is across the Rift, a chasm
 * over the map's depth layers (as B2's Gap), crossed on foot by the old Heart line's open trestle (the B2 pieces): its
 * void cells walkable, every other Rift cell blocked; the Deep Delver on its landing is the only way into the Heart.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { WalkingMode } from '../../src/entities/WalkingMode.js';
import { validateDepthArt } from '../../src/core/schemaValidationDepth.js';
import { readPngAlpha } from '../helpers/pngAlpha.js';
import type { DepthArt, MapData } from '../../src/types/index.js';

const id = 'ert-deepmine-b4';
const map = parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf8')) as MapData;
const src = parse(readFileSync(`assets-src/maps/${id}.yaml`, 'utf8'));
const rows: string[] = (src.ground as string).trimEnd().split('\n');
const void_ = (x: number, y: number): boolean => rows[y]?.[x] === 'x';
const coll = new CollisionMap(map);
const walk = new WalkingMode();
const open = (x: number, y: number): boolean => coll.isWalkable(x, y, walk);
const objects = (src.objects ?? []) as { parts?: string[][]; x: number; y: number }[];
const bridge = objects.filter((o) => /^cs3_trestle_open_/.test(o.parts?.[0]?.[0] ?? '')).map((o) => `${o.x},${o.y}`);
const boss = (map.scriptedEncounters ?? []).find((e) => e.isBoss && e.enemyIds.includes('deep_delver'));
const heart = map.npcs.find((n) => n.id === 'cs09_chest_heart');

function reach(from: [number, number], blocked: Set<string>): Set<string> {
  const seen = new Set([`${from[0]},${from[1]}`]);
  const q = [from];
  for (let i = 0; i < q.length; i++) {
    const [x, y] = q[i];
    for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]] as [number, number][]) {
      const k = `${nx},${ny}`;
      if (seen.has(k) || blocked.has(k) || !open(nx, ny)) continue;
      seen.add(k);
      q.push([nx, ny]);
    }
  }
  return seen;
}

describe('the Deepmine B4 Rift and its walked trestle (CS-L152)', () => {
  it('has depth layers over the Rift, its void clear in the chunks away from its rim and the trestle', () => {
    const depth = map.art?.depth as DepthArt;
    expect(() => validateDepthArt(depth, map.width, map.height)).not.toThrow();
    expect(depth.layers.map((l) => l.image)).toEqual(['assets/sprites/depth/deepmine_far.png', 'assets/sprites/depth/deepmine_mid.png']);
    const art = map.art as NonNullable<MapData['art']>;
    const cols = Math.ceil(map.width / art.chunk);
    const on = new Set(bridge);
    let clear = 0;
    for (let y = 1; y < map.height - 1; y++) {
      for (let x = 1; x < map.width - 1; x++) {
        if (!void_(x, y)) continue;
        expect(depth.rects.some(([a, b, c, d]) => a <= x && x <= c && b <= y && y <= d), `${x},${y}`).toBe(true);
        let deep = true;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) deep &&= void_(x + dx, y + dy) && !on.has(`${x + dx},${y + dy}`);
        if (!deep) continue;
        const png = readPngAlpha(art.below[Math.floor(y / art.chunk) * cols + Math.floor(x / art.chunk)]);
        const px = (x % art.chunk) * art.tile + art.tile / 2, py = (y % art.chunk) * art.tile + art.tile / 2;
        expect(png.alpha[py * png.width + px], `${x},${y}`).toBe(0);
        clear++;
      }
    }
    expect(clear).toBeGreaterThan(80);
  });

  it('the trestle\'s cells over the void are walkable and no other Rift cell is', () => {
    expect(bridge.length).toBeGreaterThan(12);
    for (let y = 0; y < map.height; y++) {
      for (let x = 0; x < map.width; x++) {
        if (void_(x, y)) expect(open(x, y), `${x},${y}`).toBe(bridge.includes(`${x},${y}`));
      }
    }
    expect(bridge.every((k) => void_(...(k.split(',').map(Number) as [number, number])))).toBe(true);
  });

  it('the Heart (its boss chest) is reached only over the trestle, past the Deep Delver on its landing', () => {
    // the boss is a scripted encounter: stepping on its cell starts the fight, so the walk must pass it
    expect(boss).toBeDefined();
    expect(heart).toBeDefined();
    const start = map.entrances?.arrival as [number, number];
    const bossCell = `${boss?.x},${boss?.y}`;
    const chestNeighbours = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([dx, dy]) => `${(heart?.x ?? 0) + dx},${(heart?.y ?? 0) + dy}`);
    const withBoss = reach(start, new Set([bossCell]));
    expect(chestNeighbours.some((k) => withBoss.has(k))).toBe(false);
    const past = reach(start, new Set());
    expect(chestNeighbours.some((k) => past.has(k))).toBe(true);
    const noBridge = reach(start, new Set(bridge));
    expect(chestNeighbours.some((k) => noBridge.has(k))).toBe(false);
  });
});
