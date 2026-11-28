/**
 * The curve model's walk as a timeline (pass S1, docs/STEPS_FF1_PLAN.md 3.4, 5.5): `curveOf(ctx, { trace })` records
 * it, and `replayCurve` re-derives every stage's point, fights and start gold from it for any per-stage `grind` and
 * any per-cell / per-map weighting, without re-routing (the routes do not depend on grind). With the identity
 * weighting and quest.yaml's grinds the replay equals `curveOf` (tests/progression/curveReplay.test.ts).
 */
import type { EncounterEntry, FieldMode, MapData } from '../types/index.js';
import type { QuestPlace } from './questTypes.js';
import type { QuestContext } from './questProofs.js';
import { lateOf } from './questLateData.js';
import { encounterAt, explorationTables, tableRewards } from './questExplore.js';
import { fractionalLevel, MODE_RATE } from './questCurve.js';

export type TraceEvent =
  | { k: 'start'; stage: string }
  | { k: 'end'; stage: string }
  | { k: 'assume'; stage: string; xp: number }
  | { k: 'walk'; stage: string | null; grind: number; cells: QuestPlace[] }
  | { k: 'battle'; stage: string | null; enemies: string[]; gold: number };

export interface CurveTrace { events: TraceEvent[] }

/** How one replay weighs the walk (the identity is today's model). */
export interface ReplayWeights {
  /** Expected fights of one route cell before grind: today MODE_RATE[mode] / mean of its table's rate. */
  routeCell?: (map: MapData, c: QuestPlace, table: readonly EncounterEntry[], base: number) => number;
  /** Expected fights of a map's exploration per table: today explorationTables(map). */
  explore?: (map: MapData, base: Map<readonly EncounterEntry[], number>) => Map<readonly EncounterEntry[], number>;
}

export interface ReplayPoint { stage: string; level: number; at: 'boss' | 'end' | 'assumed'; fights: number }

export interface ReplayResult {
  points: Map<string, ReplayPoint>;
  startGold: Map<string, number>;
  /** Per stage: the route fights before grind and the exploration fights (the grind fit's inputs). */
  route: Map<string, number>;
  explore: Map<string, number>;
  order: string[];
}

const mean = (r: { min: number; max: number }): number => (r.min + r.max) / 2;

export function replayCurve(ctx: QuestContext, trace: CurveTrace, grind: (stage: string | null, fileGrind: number) => number,
  w: ReplayWeights = {}): ReplayResult {
  const data = lateOf(ctx);
  const { world } = ctx;
  let xp = 0;   // a full run (the fit never uses `--stage`)
  let gold = data.startGold;
  const out: ReplayResult = { points: new Map(), startGold: new Map(), route: new Map(), explore: new Map(), order: [] };
  const fightsBy = new Map<string, number>();
  const assumed = new Set<string>();
  const explored = new Set<string>([world.worldMap]);
  const level = (): number => fractionalLevel(xp / 4);
  const bump = (m: Map<string, number>, s: string | null, n: number): void => { if (s) m.set(s, (m.get(s) ?? 0) + n); };
  for (const e of trace.events) {
    if (e.k === 'start') out.startGold.set(e.stage, gold);
    else if (e.k === 'assume') { xp = Math.max(xp, e.xp); assumed.add(e.stage); }
    else if (e.k === 'end') {
      if (!out.points.has(e.stage)) {
        out.points.set(e.stage, { stage: e.stage, level: level(), at: assumed.has(e.stage) ? 'assumed' : 'end', fights: fightsBy.get(e.stage) ?? 0 });
      }
    } else if (e.k === 'walk') {
      if (e.stage && !out.order.includes(e.stage)) out.order.push(e.stage);
      const g = grind(e.stage, e.grind);
      for (const c of e.cells) {
        const map = world.maps.get(c.map);
        if (!map) continue;
        if (!explored.has(c.map)) {
          explored.add(c.map);
          const base = explorationTables(map);
          for (const [t, n] of (w.explore ? w.explore(map, base) : base)) {
            const r = tableRewards(data, t);
            xp += n * r.xp; gold += n * r.gold;
            bump(fightsBy, e.stage, n); bump(out.explore, e.stage, n);
          }
        }
        const enc = encounterAt(map, c.x, c.y, c.mode as FieldMode);
        if (!enc) continue;
        const base = MODE_RATE[c.mode as FieldMode] / mean(enc.rate);
        const n = w.routeCell ? w.routeCell(map, c, enc.table, base) : base;
        const r = tableRewards(data, enc.table);
        xp += g * n * r.xp; gold += g * n * r.gold;
        bump(fightsBy, e.stage, g * n); bump(out.route, e.stage, n);
      }
    } else {
      const s = e.stage ? world.stages.get(e.stage) : undefined;
      if (s && !out.points.has(s.id) && s.boss.some((b) => e.enemies.includes(b))) {
        out.points.set(s.id, { stage: s.id, level: level(), at: 'boss', fights: fightsBy.get(s.id) ?? 0 });
      }
      for (const id of e.enemies) {
        const r = data.enemies.get(id);
        xp += r?.xp ?? 0; gold += r?.gold ?? 0;
      }
      gold -= e.gold;
    }
  }
  return out;
}
