/**
 * Exploration by the clear tour (pass S1, docs/STEPS_ORIG_PLAN.md D-S5, variant M; user ruling 2026-11-28): for a map
 * named by `quest.yaml`'s `exploreTour`, the curve model's one exploration is the tour over every chest, stair and boss
 * of each walkable section (from each of its entrances), not one pass over every walkable cell. The fights are the
 * per-step odds summed over the tour's cells. Map-local and static (terrain on foot, standing NPCs block, transitions
 * end a walk), deterministic: nearest neighbour then 2-opt on BFS distances, ties by cell index (the heuristic that
 * measured the original's figures, so both sides are measured alike).
 */
import type { EncounterEntry, MapData } from '../types/index.js';
import { baseTerrain, terrainAllows } from '../systems/fieldRules.js';
import { encounterAt, explorationTables, stepFights } from './questExplore.js';
import { globMatch } from './questData.js';

const DIRS: ReadonlyArray<readonly [number, number]> = [[0, 1], [0, -1], [-1, 0], [1, 0]];

/** Nearest neighbour from point 0, then 2-opt with a free end (ties by index). */
export function tourLength(dm: number[][]): { length: number; order: number[] } {
  const n = dm.length;
  const order = [0];
  const left = new Set(Array.from({ length: n - 1 }, (_, i) => i + 1));
  while (left.size) {
    const cur = order[order.length - 1];
    let best = -1;
    for (const j of left) if (best < 0 || dm[cur][j] < dm[cur][best]) best = j;
    order.push(best);
    left.delete(best);
  }
  const len = (o: number[]): number => o.slice(1).reduce((s, v, i) => s + dm[o[i]][v], 0);
  let bestLen = len(order);
  let improved = true;
  while (improved) {
    improved = false;
    for (let i = 1; i < order.length - 1; i++) {
      for (let j = i + 1; j < order.length; j++) {
        const cand = [...order.slice(0, i), ...order.slice(i, j + 1).reverse(), ...order.slice(j + 1)];
        const l = len(cand);
        if (l < bestLen) { order.splice(0, order.length, ...cand); bestLen = l; improved = true; }
      }
    }
  }
  return { length: bestLen, order };
}

interface Bfs { dist: Map<number, number>; par: Map<number, number>; ends: Set<number> }

function bfsFrom(map: MapData, src: number, open: (k: number) => boolean, end: (k: number) => boolean): Bfs {
  const w = map.width;
  const dist = new Map([[src, 0]]);
  const par = new Map<number, number>();
  const ends = new Set<number>();
  const q = [src];
  for (let i = 0; i < q.length; i++) {
    const c = q[i];
    if (i > 0 && end(c)) continue;
    const x = c % w;
    const y = Math.floor(c / w);
    for (const [dx, dy] of DIRS) {
      const nx = x + dx;
      const ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= w || ny >= map.height) continue;
      const k = ny * w + nx;
      if (dist.has(k) || !(open(k) || end(k))) continue;
      dist.set(k, dist.get(c)! + 1);
      par.set(k, c);
      if (end(k)) ends.add(k);
      q.push(k);
    }
  }
  return { dist, par, ends };
}

/** The tour's expected fights per table (the exploration of a map named by `exploreTour`). */
export function exploreTourTables(map: MapData): Map<readonly EncounterEntry[], number> {
  const w = map.width;
  const key = (x: number, y: number): number => y * w + x;
  const standing = new Set(map.npcs.filter((n) => !n.wander && !n.hideIf).map((n) => key(n.x, n.y)));
  const stairs = new Set(map.transitions.map((t) => key(t.x, t.y)));
  const open = (k: number): boolean => !standing.has(k) && !stairs.has(k)
    && terrainAllows('walking', baseTerrain(map, k % w, Math.floor(k / w)));
  const isStair = (k: number): boolean => stairs.has(k);
  const out = new Map<readonly EncounterEntry[], number>();
  const seen = new Set<number>();
  const starts = Object.values(map.entrances ?? {}).map(([x, y]) => key(x, y)).sort((a, b) => a - b);
  for (const s of starts) {
    if (seen.has(s) || !open(s)) continue;
    const reach = bfsFrom(map, s, open, isStair);
    for (const k of reach.dist.keys()) if (!stairs.has(k)) seen.add(k);
    const pts = [s];
    for (const n of map.npcs) {
      if (!n.chestItem) continue;
      const c = DIRS.map(([dx, dy]) => key(n.x + dx, n.y + dy)).filter((k) => reach.dist.has(k) && !stairs.has(k)).sort((a, b) => a - b)[0];
      if (c !== undefined) pts.push(c);
    }
    pts.push(...[...reach.ends].sort((a, b) => a - b));
    for (const e of map.scriptedEncounters ?? []) {
      if (!e.isBoss) continue;
      const c = [[0, 0], ...DIRS].map(([dx, dy]) => key(e.x + dx, e.y + dy)).filter((k) => reach.dist.has(k)).sort((a, b) => a - b)[0];
      if (c !== undefined) pts.push(c);
    }
    const uniq = [...new Set(pts)];
    const runs = uniq.map((p) => bfsFrom(map, p, open, isStair));
    const t = tourLength(uniq.map((_, i) => uniq.map((q) => runs[i].dist.get(q) ?? 1e6)));
    for (let i = 1; i < t.order.length; i++) {
      const { par } = runs[t.order[i - 1]];
      for (let c: number | undefined = uniq[t.order[i]]; c !== undefined && par.has(c); c = par.get(c)) {
        if (stairs.has(c)) continue;
        const enc = encounterAt(map, c % w, Math.floor(c / w), 'walking');
        if (enc) out.set(enc.table, (out.get(enc.table) ?? 0) + stepFights(enc, 1));
      }
    }
  }
  return out;
}

/** A map's one exploration: its clear tour when `exploreTour` names it (variant M), else every walkable cell. */
export function explorationOf(exploreTour: readonly string[] | undefined, map: MapData): Map<readonly EncounterEntry[], number> {
  return exploreTour?.some((g) => globMatch(map.id, g)) ? exploreTourTables(map) : explorationTables(map);
}
