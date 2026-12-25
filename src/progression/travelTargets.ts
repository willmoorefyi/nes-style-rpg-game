/**
 * `assets/data/orig-travel.yaml` (docs/STEPS_ORIG_PLAN.md 3.1): the original's travel and encounter targets, and the check of
 * one run's figures against them (rows for the report and the test).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parse } from 'yaml';
import type { QuestContext } from './questProofs.js';
import { inWindow, legSteps, stepWindow, type LegTarget, type TravelTolerance } from './travelMeasure.js';
import { dungeonFigures, type DungeonTarget } from './travelDungeon.js';

export interface TravelTargets {
  tolerance: TravelTolerance;
  legs: LegTarget[];
  exceptions: Array<{ leg: string; ruling: string }>;
  dungeons: DungeonTarget[];
  chances: { world: Record<string, number>; maps: Record<string, number>; enforce: boolean };
}

export interface TravelRow {
  kind: 'leg' | 'cells' | 'chests' | 'story' | 'clear';
  id: string;
  orig: number;
  window: [number, number];
  value: number | null;
  ok: boolean;
  enforce: boolean;
  exempt?: string;
  battles?: number;
  detail?: string;
}

export function loadTravelTargets(root: string): TravelTargets {
  return parse(readFileSync(join(root, 'assets/data/orig-travel.yaml'), 'utf8')) as TravelTargets;
}

/** Every leg and dungeon row (a leg with a ruled exception is reported, never failed). */
export function travelRows(ctx: QuestContext, t: TravelTargets, only?: Set<string>): TravelRow[] {
  const rows: TravelRow[] = [];
  for (const leg of t.legs) {
    if (only && !only.has(leg.id)) continue;
    const f = legSteps(ctx, leg);
    const w = stepWindow(leg.orig, t.tolerance);
    const exempt = t.exceptions.find((e) => e.leg === leg.id)?.ruling;
    const detour = f.steps && f.manhattan ? (f.steps / f.manhattan).toFixed(2) : '-';
    rows.push({ kind: 'leg', id: leg.id, orig: leg.orig, window: w, value: f.steps, ok: !!exempt || inWindow(f.steps, w),
      enforce: leg.enforce && !exempt, exempt, battles: f.battles,
      detail: `modes ${JSON.stringify(f.byMode)} detour ${detour} (the original ${leg.origDetour ?? '-'}) side ${f.side ?? '-'} (the original ${leg.origSide ?? '-'})` });
  }
  for (const d of t.dungeons) {
    if (only && !only.has(d.id)) continue;
    const f = dungeonFigures(ctx, d);
    const cellsMin = Math.ceil(d.orig.cells * t.tolerance.cellsMin);
    const slack = Math.max(t.tolerance.chestsSlack.min, Math.round(d.orig.chests * t.tolerance.chestsSlack.ratio));
    const chestsMin = Math.max(0, d.orig.chests - slack);
    const sw = stepWindow(d.orig.story, t.tolerance);
    const cw = stepWindow(d.orig.clear, t.tolerance);
    rows.push({ kind: 'cells', id: d.id, orig: d.orig.cells, window: [cellsMin, Infinity], value: f.cells, ok: f.cells >= cellsMin, enforce: d.enforce });
    rows.push({ kind: 'chests', id: d.id, orig: d.orig.chests, window: [chestsMin, Infinity], value: f.chests, ok: f.chests >= chestsMin, enforce: d.enforce });
    rows.push({ kind: 'story', id: d.id, orig: d.orig.story, window: sw, value: f.story, ok: inWindow(f.story, sw), enforce: d.enforce, battles: f.storyBattles });
    rows.push({ kind: 'clear', id: d.id, orig: d.orig.clear, window: cw, value: f.clear, ok: inWindow(f.clear, cw), enforce: d.enforce, battles: f.clearBattles });
  }
  return rows;
}

/** A map's or zone's chance against the table (plan 4.3): mismatches as text. */
export function chanceMismatches(ctx: QuestContext, t: TravelTargets): string[] {
  const out: string[] = [];
  for (const [id, want] of Object.entries(t.chances.maps)) {
    const m = (ctx.world.maps.get(id) ?? ctx.world.siteMaps.get(id)) as ({ encounterChance?: number } & object) | undefined;   // pass CS: site maps too
    if (!m) { out.push(`${id}: no such map`); continue; }
    if (m.encounterChance !== want) out.push(`${id}: encounterChance ${m.encounterChance ?? 'missing'}, want ${want}`);
  }
  return out;
}
