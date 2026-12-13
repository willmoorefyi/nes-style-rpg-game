/**
 * The curve model's per-cell rewards (docs/WORLD_PLAN.md 6.0 (d)), split from questCurve.ts (INT-W2c): a table's
 * expected xp and gold per fight, the table and rate in force on a cell, and one exploration of a map.
 */
import type { EncounterEntry, EncounterRate, FieldMode, MapData } from '../types/index.js';
import { baseTerrain, terrainAllows } from '../systems/fieldRules.js';
import type { LateData } from './questLateData.js';

const DEFAULT_RATE: EncounterRate = { min: 20, max: 30 };

/** Expected xp and gold of one fight from a table. */
export function tableRewards(data: LateData, table: readonly EncounterEntry[]): { xp: number; gold: number } {
  let w = 0;
  let xp = 0;
  let gold = 0;
  for (const e of table) {
    let ex = 0;
    let eg = 0;
    const add = (id: string, n: number): void => {
      const r = data.enemies.get(id);
      ex += n * (r?.xp ?? 0);
      eg += n * (r?.gold ?? 0);
    };
    if (e.groups) for (const g of e.groups) add(g.id, (g.min + (g.max ?? g.min)) / 2);
    else for (const id of e.enemies ?? []) add(id, 1);
    w += e.weight;
    xp += e.weight * ex;
    gold += e.weight * eg;
  }
  return w > 0 ? { xp: xp / w, gold: gold / w } : { xp: 0, gold: 0 };
}

/** The table and odds in force on a cell in a mode (the first zone whose rects hold it and whose modes allow it):
 *  the legacy rate, or FF1's chance out of 256 (pass S1: a zone's own chance or rate, else the map's). */
export function encounterAt(map: MapData, x: number, y: number, mode: FieldMode):
  { table: readonly EncounterEntry[]; rate: EncounterRate; chance?: number } | null {
  const zones = map.encounterZones ?? [];
  const at = zoneAt(map, zones, x, y, mode);
  if (at >= 0) {
    const z = zones[at];
    if (!z.encounters.length) return null;
    const chance = z.encounterChance ?? (z.encounterRate ? undefined : map.encounterChance);
    return { table: z.encounters, rate: z.encounterRate ?? map.encounterRate ?? DEFAULT_RATE, chance };
  }
  if (mode !== 'walking' && mode !== 'canoe') return null;
  return map.encounters?.length
    ? { table: map.encounters, rate: map.encounterRate ?? DEFAULT_RATE, chance: map.encounterChance } : null;
}

type Zones = NonNullable<MapData['encounterZones']>;
interface ZoneGrid { zones: number; rects: number; w: number; h: number; byMode: Map<FieldMode, Int32Array> }
/** TS2-3: per zone list, each mode's first zone by cell (the scan below, done once per cell; the overworld has 34
 *  zones of 5,050 rects, and the curve model asks for every cell of its walk). A list whose zone or rect count
 *  changed is scanned again. */
const ZONE_GRIDS = new WeakMap<Zones, ZoneGrid>();

/** The index of the first zone whose rects hold (x, y) and whose modes allow `mode`, or -1 (the scan of before). */
function zoneScan(zones: Zones, x: number, y: number, mode: FieldMode): number {
  for (let i = 0; i < zones.length; i++) {
    const z = zones[i];
    if (!z.rects.some(([x0, y0, x1, y1]) => x >= x0 && x <= x1 && y >= y0 && y <= y1)) continue;
    if (!(z.modes ?? ['walking', 'canoe']).includes(mode)) continue;
    return i;
  }
  return -1;
}

function zoneAt(map: MapData, zones: Zones, x: number, y: number, mode: FieldMode): number {
  const w = map.width, h = map.height;
  if (!zones.length) return -1;
  if (!(x >= 0 && y >= 0 && x < w && y < h && Number.isInteger(x) && Number.isInteger(y))) return zoneScan(zones, x, y, mode);
  const rects = zones.reduce((n, z) => n + z.rects.length, 0);
  let g = ZONE_GRIDS.get(zones);
  if (!g || g.zones !== zones.length || g.rects !== rects || g.w !== w || g.h !== h) {
    g = { zones: zones.length, rects, w, h, byMode: new Map() };
    ZONE_GRIDS.set(zones, g);
  }
  let grid = g.byMode.get(mode);
  if (!grid) {
    grid = new Int32Array(w * h).fill(-1);
    for (let i = zones.length - 1; i >= 0; i--) {             // the first zone in order wins: paint the last first
      const z = zones[i];
      if (!(z.modes ?? ['walking', 'canoe']).includes(mode)) continue;
      for (const [x0, y0, x1, y1] of z.rects) {
        for (let cy = Math.max(0, Math.ceil(y0)); cy <= Math.min(h - 1, Math.floor(y1)); cy++) {
          for (let cx = Math.max(0, Math.ceil(x0)); cx <= Math.min(w - 1, Math.floor(x1)); cx++) grid[cy * w + cx] = i;
        }
      }
    }
    g.byMode.set(mode, grid);
  }
  return grid[y * w + x];
}

/** Expected fights of one step under `enc`, times `mult` (grind x the mode's rate): mult x chance / 256, else the
 *  legacy mult / mean steps (today's expression, so legacy data gives the same figures to the bit). */
export function stepFights(enc: { rate: EncounterRate; chance?: number }, mult: number): number {
  return enc.chance !== undefined ? mult * enc.chance / 256 : mult / ((enc.rate.min + enc.rate.max) / 2);
}

/** One exploration of a map: a pass over every walkable cell with a walking encounter table (see the header). */
export function explorationRewards(data: LateData, map: MapData): { fights: number; xp: number; gold: number } {
  let fights = 0;
  let xp = 0;
  let gold = 0;
  for (const [table, n] of explorationTables(map)) {
    const r = tableRewards(data, table);
    fights += n;
    xp += n * r.xp;
    gold += n * r.gold;
  }
  return { fights, xp, gold };
}

/** The fights one exploration of a map expects, per encounter table (questCurve.test.ts rolls them). */
export function explorationTables(map: MapData): Map<readonly EncounterEntry[], number> {
  const out = new Map<readonly EncounterEntry[], number>();
  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      if (!terrainAllows('walking', baseTerrain(map, x, y))) continue;
      const enc = encounterAt(map, x, y, 'walking');
      if (enc) out.set(enc.table, (out.get(enc.table) ?? 0) + stepFights(enc, 1));
    }
  }
  return out;
}
