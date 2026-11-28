/**
 * Dungeon figures against FF1's (docs/STEPS_FF1_PLAN.md 3.2; pass S1): per map the walkable cells reachable from its
 * arrivals, the story route (start to the goal through the dungeon's stairs) and the clear tour per section (the
 * arrival, the open cell of every chest, every stair and the goal) by nearest neighbour then 2-opt on BFS distances.
 * Every step is `fieldStep` in the late state (travelMeasure.lateState). Deterministic: ties by cell index.
 */
import type { MapData } from '../types/index.js';
import type { QuestPlace } from './questTypes.js';
import { fieldStep } from '../systems/fieldRules.js';
import { stepTo } from '../systems/worldWrap.js';
import { arrivalOf } from './questCatalog.js';
import type { QuestContext } from './questProofs.js';
import { lateState, stepChance } from './travelMeasure.js';

export interface DungeonTarget {
  id: string;
  maps: string[];
  start: { map: string; entrance: string };
  goal: { boss?: string; npc?: [string, string]; exit?: [string, string] };
  ff1: { cells: number; chests: number; story: number; clear: number };
  enforce: boolean;
}

export interface DungeonFigures {
  id: string; cells: number; chests: number; story: number | null; storyBattles: number;
  clear: number; clearBattles: number;
}

const DIRS: ReadonlyArray<readonly [number, number]> = [[0, 1], [0, -1], [-1, 0], [1, 0]];
type Cell = { x: number; y: number };
const key = (c: Cell): number => c.y * 4096 + c.x;

interface Step { to: Cell; transition: boolean; next?: QuestPlace }

function steps(ctx: QuestContext, map: MapData, at: Cell, fs: ReturnType<typeof fieldState>): Step[] {
  const out: Step[] = [];
  for (const [dx, dy] of DIRS) {
    const to = stepTo(map, at, dx, dy);
    if (!to) continue;
    const r = fieldStep(map, at, to, fs);
    if (!r.ok || r.mode !== 'walking') continue;   // on foot: a dungeon's water is not crossed by the canoe ability
    if (r.transition) out.push({ to, transition: true, next: arrivalOf(ctx.world, r.transition) ?? undefined });
    else out.push({ to, transition: false });
  }
  return out;
}

function fieldState(ctx: QuestContext, map: string) {
  const s = lateState(ctx, { map, x: 0, y: 0, mode: 'walking' });
  return { flags: s.flags, items: s.items, vehicles: s.vehicles, mode: 'walking' as const };
}

/** BFS on one map from `src`; stairs end a walk (their cells get a distance). */
function bfs(ctx: QuestContext, map: MapData, src: Cell): { dist: Map<number, number>; par: Map<number, number>; stairs: Set<number> } {
  const fs = fieldState(ctx, map.id);
  const dist = new Map([[key(src), 0]]);
  const par = new Map<number, number>();
  const stairs = new Set<number>();
  const queue: Cell[] = [src];
  for (let i = 0; i < queue.length; i++) {
    const c = queue[i];
    for (const s of steps(ctx, map, c, fs)) {
      const k = key(s.to);
      if (dist.has(k)) continue;
      dist.set(k, dist.get(key(c))! + 1);
      par.set(k, key(c));
      if (s.transition) stairs.add(k);
      else queue.push(s.to);
    }
  }
  return { dist, par, stairs };
}

const cellOf = (k: number): Cell => ({ x: k % 4096, y: Math.floor(k / 4096) });

function goalCells(ctx: QuestContext, d: DungeonTarget): Array<{ map: string; cells: Cell[] }> {
  const g = d.goal;
  const around = (c: Cell): Cell[] => [c, ...DIRS.map(([dx, dy]) => ({ x: c.x + dx, y: c.y + dy }))];
  if (g.boss) {
    const m = ctx.world.maps.get(g.boss)!;
    return [{ map: g.boss, cells: (m.scriptedEncounters ?? []).filter((e) => e.isBoss).flatMap((e) => around(e)) }];
  }
  if (g.npc) {
    const m = ctx.world.maps.get(g.npc[0])!;
    return [{ map: g.npc[0], cells: m.npcs.filter((n) => n.id === g.npc![1]).flatMap((n) => around(n)) }];
  }
  const m = ctx.world.maps.get(g.exit![0])!;
  return [{ map: g.exit![0], cells: m.transitions.filter((t) => t.targetEntrance === g.exit![1]) }];
}

/** The story route: BFS over (map, cell) through the dungeon's own stairs; steps and expected battles. */
function story(ctx: QuestContext, d: DungeonTarget, start: QuestPlace): { steps: number | null; battles: number } {
  const own = new Set(d.maps);
  const goals = goalCells(ctx, d);
  const isGoal = (m: string, c: Cell): boolean => goals.some((g) => g.map === m && g.cells.some((q) => q.x === c.x && q.y === c.y));
  const k = (m: string, c: Cell): string => `${m}|${c.x},${c.y}`;
  const prev = new Map<string, string | null>([[k(start.map, start), null]]);
  const queue: Array<{ map: string; c: Cell; n: number; b: number }> = [{ map: start.map, c: start, n: 0, b: 0 }];
  for (let i = 0; i < queue.length; i++) {
    const q = queue[i];
    if (isGoal(q.map, q.c) && i > 0) return { steps: q.n, battles: q.b };
    const map = ctx.world.maps.get(q.map)!;
    for (const s of steps(ctx, map, q.c, fieldState(ctx, q.map))) {
      const at = s.transition ? s.next : { map: q.map, ...s.to, mode: 'walking' as const };
      if (!at || !own.has(at.map)) {
        if (s.transition && d.goal.exit && isGoal(q.map, s.to)) return { steps: q.n + 1, battles: q.b };
        continue;
      }
      const kk = k(at.map, at);
      if (prev.has(kk)) continue;
      prev.set(kk, k(q.map, q.c));
      const b = s.transition ? 0 : stepChance(map, s.to.x, s.to.y, 'walking');
      queue.push({ map: at.map, c: at, n: q.n + 1, b: q.b + b });
    }
  }
  return { steps: null, battles: 0 };
}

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

export function dungeonFigures(ctx: QuestContext, d: DungeonTarget): DungeonFigures {
  const startMap = ctx.world.maps.get(d.start.map)!;
  const e = startMap.entrances?.[d.start.entrance];
  const out: DungeonFigures = { id: d.id, cells: 0, chests: 0, story: null, storyBattles: 0, clear: 0, clearBattles: 0 };
  if (!e) return out;
  const start: QuestPlace = { map: d.start.map, x: e[0], y: e[1], mode: 'walking' };
  const st = story(ctx, d, start);
  out.story = st.steps;
  out.storyBattles = st.battles;
  const goals = goalCells(ctx, d);
  for (const id of d.maps) {
    const map = ctx.world.maps.get(id)!;
    const arrivals: Cell[] = id === start.map ? [start] : [];
    for (const m of d.maps) for (const t of ctx.world.maps.get(m)!.transitions) {
      const a = t.targetMap === id ? arrivalOf(ctx.world, t) : null;
      if (a && !arrivals.some((c) => c.x === a.x && c.y === a.y)) arrivals.push(a);
    }
    const seen = new Set<number>();
    for (const a of arrivals) {
      if (seen.has(key(a))) continue;
      const { dist, stairs } = bfs(ctx, map, a);
      const walk = [...dist.keys()].filter((k) => !stairs.has(k));
      walk.forEach((k) => seen.add(k));
      out.cells += walk.length;
      const pts = [key(a)];
      for (const n of map.npcs) {
        if (!n.chestItem) continue;
        const open = DIRS.map(([dx, dy]) => key({ x: n.x + dx, y: n.y + dy })).filter((k) => dist.has(k) && !stairs.has(k)).sort((p, q) => p - q)[0];
        if (open !== undefined) { out.chests++; pts.push(open); }
      }
      pts.push(...[...stairs].sort((p, q) => p - q));
      for (const g of goals) if (g.map === id) {
        const c = g.cells.map(key).filter((k) => dist.has(k)).sort((p, q) => p - q)[0];
        if (c !== undefined) pts.push(c);
      }
      const uniq = [...new Set(pts)];
      const runs = uniq.map((p) => bfs(ctx, map, cellOf(p)));
      const dm = uniq.map((_, i) => uniq.map((q) => runs[i].dist.get(q) ?? 1e6));
      const t = tourLength(dm);
      out.clear += t.length;
      for (let i = 1; i < t.order.length; i++) {
        const { par } = runs[t.order[i - 1]];
        const { stairs: st } = runs[t.order[i - 1]];
        for (let c: number | undefined = uniq[t.order[i]]; c !== undefined && par.has(c); c = par.get(c)) {
          if (st.has(c)) continue;
          const cc = cellOf(c);
          out.clearBattles += stepChance(map, cc.x, cc.y, 'walking');
        }
      }
    }
  }
  return out;
}
