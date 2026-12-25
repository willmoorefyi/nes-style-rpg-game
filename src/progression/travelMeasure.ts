/**
 * Travel measurement against the original's figures (docs/STEPS_ORIG_PLAN.md 3.2; pass S1). Pure: reads the compiled maps through
 * the verifier's model. A leg is the verifier's `route()` from the origin's world arrival to the target's door, in the
 * leg's modes, in the late state (the saturation closure's flags and items, the ship parked at the leg's dock); its
 * expected battles are the sum over stepped world cells of the cell's per-step chance times the mode multiplier.
 * Dungeons are travelDungeon.ts's.
 */
import type { FieldMode, MapData, VehicleState } from '../types/index.js';
import type { QuestPlace, QuestState } from './questTypes.js';
import type { QuestContext } from './questProofs.js';
import { closure } from './questProofs.js';
import { route } from './questRoute.js';
import { arrivalOf } from './questCatalog.js';
import { encounterAt, stepFights } from './questExplore.js';
import { MODE_RATE } from './questCurve.js';

export interface TravelTolerance {
  ratio: [number, number];
  shortSteps: number;
  shortBelow: number;
  cellsMin: number;
  chestsSlack: { ratio: number; min: number };
}

export interface LegTarget {
  id: string; from: string; to: string; modes: FieldMode[]; orig: number; origDetour?: number; origSide?: string;
  /** Pass S1 (5.3.5 check 3): the game's own entry side where the original's is unreachable (the record says why). */
  side?: string;
  /** The side on the compiled world where its objects turn the last steps (the source gate keeps `side`). */
  compiledSide?: string;
  ship?: string; enforce: boolean;
}

export interface LegFigures {
  id: string;
  steps: number | null;
  byMode: Partial<Record<FieldMode, number>>;
  battles: number;
  manhattan: number;
  side: string | null;
}

/** The step window of a figure of the original (plan 3.1: the ratio window, or ±shortSteps below shortBelow). */
export function stepWindow(orig: number, t: TravelTolerance): [number, number] {
  if (orig < t.shortBelow) return [Math.max(0, orig - t.shortSteps), orig + t.shortSteps];
  return [Math.round(orig * t.ratio[0]), Math.round(orig * t.ratio[1])];
}

export const inWindow = (v: number | null, w: [number, number]): boolean => v !== null && v >= w[0] && v <= w[1];

/** The probability of a battle on one step of a cell in a mode (encounterChance / 256, else the legacy 1 / mean). */
export function stepChance(map: MapData, x: number, y: number, mode: FieldMode): number {
  const enc = encounterAt(map, x, y, mode);
  if (!enc) return 0;
  return stepFights(enc, MODE_RATE[mode]);
}

/** The late state: the closure's flags and items, every vehicle off the map but the leg's ship. */
export function lateState(ctx: QuestContext, place: QuestPlace, vehicles: VehicleState[] = []): QuestState {
  const sat = closure(ctx);
  return { flags: new Set(sat.flags), items: new Set(sat.items), vehicles, gold: 0, place, fired: [] };
}

/** The world door next to an entrance's arrival cell, and the place it leads to. */
export function doorOf(ctx: QuestContext, entrance: string): QuestPlace | null {
  const w = ctx.world.maps.get(ctx.world.worldMap)!;
  const e = w.entrances?.[entrance];
  if (!e) return null;
  const t = w.transitions.find((tr) => Math.abs(tr.x - e[0]) + Math.abs(tr.y - e[1]) === 1);
  return t ? arrivalOf(ctx.world, t) : null;
}

function wrapDelta(a: number, b: number, n: number, wrap: boolean): number {
  const d = b - a;
  if (!wrap) return d;
  return ((d % n) + n + Math.floor(n / 2)) % n - Math.floor(n / 2);
}

/** The compass side the path's last 8 steps come from ('N' = moving south into the site), as phase 1 measured it. */
export function entrySide(path: readonly QuestPlace[], map: MapData): string | null {
  const own = path.filter((p) => p.map === map.id);
  if (own.length < 9) return null;
  const a = own[own.length - 9];
  const b = own[own.length - 1];
  const wrap = !!(map as { wrap?: boolean }).wrap;
  const dx = wrapDelta(a.x, b.x, map.width, wrap);
  const dy = wrapDelta(a.y, b.y, map.height, wrap);
  if (Math.abs(dx) >= Math.abs(dy)) return dx > 0 ? 'W' : 'E';
  return dy > 0 ? 'N' : 'S';
}

export function legSteps(ctx: QuestContext, leg: LegTarget): LegFigures {
  const w = ctx.world.maps.get(ctx.world.worldMap)!;
  const e = w.entrances?.[leg.from];
  const goal = doorOf(ctx, leg.to);
  const te = w.entrances?.[leg.to];
  const out: LegFigures = { id: leg.id, steps: null, byMode: {}, battles: 0, manhattan: 0, side: null };
  if (!e || !goal || !te) return out;
  const wrap = !!(w as { wrap?: boolean }).wrap;
  out.manhattan = Math.abs(wrapDelta(e[0], te[0], w.width, wrap)) + Math.abs(wrapDelta(e[1], te[1], w.height, wrap));
  const from: QuestPlace = { map: w.id, x: e[0], y: e[1], mode: 'walking' };
  const dock = leg.ship ? w.docks?.find((d) => d.id === leg.ship) : undefined;
  const vehicles: VehicleState[] = dock ? [{ type: 'ship', map: w.id, x: dock.x, y: dock.y }] : [];
  const path = route(ctx, from, (p) => p.map === goal.map && p.x === goal.x && p.y === goal.y,
    lateState(ctx, from, vehicles), { modes: new Set(leg.modes), exitSpell: false, maxNodes: 2_000_000 });
  if (!path) return out;
  out.steps = path.length;
  for (const p of path) {
    const mode = p.map === w.id ? p.mode : 'walking';
    out.byMode[mode] = (out.byMode[mode] ?? 0) + 1;
    if (p.map === w.id) out.battles += stepChance(w, p.x, p.y, p.mode);
  }
  out.side = entrySide([from, ...path], w);
  return out;
}
