import type { MapData } from '../../types/index.js';
import { rideCells } from '../../systems/fieldRulesRails.js';
import { slickCells } from '../../systems/fieldRulesIce.js';
import { gustCells } from '../../systems/fieldRulesWind.js';

export interface TilePos {
  x: number;
  y: number;
}

export const tileKey = (x: number, y: number): string => `${x},${y}`;

/**
 * Tiles where a step never counts towards a random battle (EB-2): warps (transitions), key-item gates and
 * scripted-encounter tiles. Roads and bridges keep their encounters.
 */
export function encounterFreeTiles(map: MapData): Set<string> {
  const tiles = new Set<string>();
  for (const t of map.transitions ?? []) tiles.add(tileKey(t.x, t.y));
  for (const g of map.keyItemGates ?? []) tiles.add(tileKey(g.x, g.y));
  for (const e of map.scriptedEncounters ?? []) tiles.add(tileKey(e.x, e.y));
  for (const k of rideCells(map)) tiles.add(k);     // CS-3: a rail ride rolls once, at its end (M5)
  for (const k of slickCells(map)) tiles.add(k);    // CS-4: a slide on glare ice is one move (M5 ice)
  for (const k of gustCells(map)) tiles.add(k);     // CS-5: a gust's cells; its push rolls at its end (FieldSites)
  return tiles;
}

/** Step filter for EncounterSystem.setStepFilter: true where a step counts. */
export function encounterStepFilter(map: MapData): (x: number, y: number) => boolean {
  const free = encounterFreeTiles(map);
  return (x, y) => !free.has(tileKey(x, y));
}
