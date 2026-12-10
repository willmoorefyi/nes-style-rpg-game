/**
 * Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 3.1 M10, D-CS6): NPCs that move on map entry (the Tusk Barrens' mammoth
 * herd). A herd NPC lists its `placements` (its own cell first); each entry into its map picks one, a seeded index
 * that advances with the map's entry count (in memory, never saved). A placement on a cell the hero is loaded onto
 * (an entrance, the saved cell) or on another herd NPC's chosen cell is skipped for the next one. The chosen cells are
 * written into a copy of the map's NPC list, so the field rules (`staticNpcAt`) and the scene see the same herd.
 * The solver (siteGraph) blocks every placement at once, so no placement can close a route. Pure TypeScript.
 */
import type { CellXY, MapData, MapNPC } from '../types/index.js';

type Cell = { x: number; y: number };

/** A small stable hash of an NPC id (the seed of its placement index). */
export function herdSeed(id: string): number {
  let h = 2166136261;
  for (let i = 0; i < id.length; i++) h = Math.imul(h ^ id.charCodeAt(i), 16777619) >>> 0;
  return h;
}

/** The placement index of an NPC with `n` placements at map entry `entry` (0 the first entry). */
export function herdIndex(id: string, n: number, entry: number): number {
  return (herdSeed(id) + entry) % n;
}

/** Every cell a map's herd may stand on (`x,y`): the solver blocks them all. */
export function herdCells(map: Pick<MapData, 'npcs'>): Set<string> {
  const out = new Set<string>();
  for (const n of map.npcs ?? []) for (const [x, y] of n.placements ?? []) out.add(`${x},${y}`);
  return out;
}

/** The map's NPC list for entry `entry`: each herd NPC moved to its chosen placement (skipping a cell in `avoid`, a
 *  cell the hero is loaded onto, or one another herd NPC took this entry); the others unchanged. Never mutates. */
export function placeHerd(npcs: readonly MapNPC[], entry: number, avoid: readonly Cell[] = []): MapNPC[] {
  const taken = new Set(avoid.map((c) => `${c.x},${c.y}`));
  for (const n of npcs) if (!n.placements) taken.add(`${n.x},${n.y}`);
  return npcs.map((n) => {
    const p: readonly CellXY[] | undefined = n.placements;
    if (!p?.length) return n;
    const start = herdIndex(n.id, p.length, entry);
    for (let k = 0; k < p.length; k++) {
      const [x, y] = p[(start + k) % p.length];
      if (taken.has(`${x},${y}`)) continue;
      taken.add(`${x},${y}`);
      return { ...n, x, y };
    }
    return n;
  });
}

/** The cells a hero may be loaded onto in a map (its named entrances). */
export function entranceCells(map: Pick<MapData, 'entrances'>): Cell[] {
  return Object.values(map.entrances ?? {}).map(([x, y]) => ({ x, y }));
}
