/**
 * The grind fit (pass S1, docs/STEPS_ORIG_PLAN.md 3.4, 5.5):
 *
 *   npm run grind-fit -- --base docs/steps_orig_base.json        the base figures (every stage's point, gold, grind)
 *   npm run grind-fit -- --estimate [--variant A|B] [--json F]  the feasibility fit on today's data, weighted as plan
 *                                                                3.4 says (the original's chances and original-length walks)
 *   npm run grind-fit -- --check docs/steps_orig_base.json       every point within ±0.5 and gold within ±15 % (S-3)
 *
 * The curve is run once with a trace (questCurveTrace.ts); every fit is a replay of that trace, so a grind vector
 * costs a replay, not a route search. Stages are fitted in witness order, earlier stages held (5.5 step 1).
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { EncounterEntry, MapData } from '../src/types/index.js';
import { loadQuestWorld } from '../src/progression/questData.js';
import { createQuestContext } from '../src/progression/questProofs.js';
import { attachLate, loadLateData } from '../src/progression/questLateData.js';
import { curveOf } from '../src/progression/questCurve.js';
import { replayCurve, type CurveTrace, type ReplayResult, type ReplayWeights } from '../src/progression/questCurveTrace.js';
import { loadTravelTargets } from '../src/progression/travelTargets.js';
import { legSteps } from '../src/progression/travelMeasure.js';
import { dungeonFigures } from '../src/progression/travelDungeon.js';

const args = process.argv.slice(2);
const opt = (n: string): string | undefined => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : undefined; };
const root = resolve(process.cwd());
const ctx = attachLate(createQuestContext(loadQuestWorld({ root }), { strict: true }), loadLateData(root, {}));
const trace: CurveTrace = { events: [] };
curveOf(ctx, { trace });
const fileGrind = new Map(ctx.world.quest.stages.map((s) => [s.id, s.grind]));

interface BaseRow { stage: string; level: number; at: string; fights: number; startGold: number | null; grind: number }
function rows(r: ReplayResult, grind: Map<string, number>): BaseRow[] {
  return ctx.world.quest.stages.map((s) => {
    const p = r.points.get(s.id);
    return { stage: s.id, level: p?.level ?? NaN, at: p?.at ?? 'none', fights: p?.fights ?? 0,
      startGold: r.startGold.get(s.id) ?? null, grind: grind.get(s.id) ?? s.grind };
  });
}

if (opt('--base')) {
  const r = replayCurve(ctx, trace, (_s, g) => g);
  writeFileSync(opt('--base')!, `${JSON.stringify({ note: 'pass S1 base (docs/STEPS_ORIG_PLAN.md 4.4)', stages: rows(r, fileGrind) }, null, 1)}\n`);
  console.log(`base: ${r.points.size} points written to ${opt('--base')}`);
}

if (opt('--check')) {
  const base = JSON.parse(readFileSync(opt('--check')!, 'utf8')).stages as BaseRow[];
  const now = rows(replayCurve(ctx, trace, (_s, g) => g), fileGrind);
  const bad = now.flatMap((n) => {
    const b = base.find((x) => x.stage === n.stage);
    if (!b || !Number.isFinite(b.level)) return [];
    const out: string[] = [];
    if (Math.abs(n.level - b.level) > 0.5) out.push(`${n.stage} L${n.level.toFixed(2)} (base ${b.level.toFixed(2)})`);
    if (b.startGold && n.startGold !== null && Math.abs(n.startGold / b.startGold - 1) > 0.15) out.push(`${n.stage} gold ${Math.round(n.startGold)} (base ${Math.round(b.startGold)})`);
    return out;
  });
  console.log(bad.length ? `check: FAIL\n  ${bad.join('\n  ')}` : 'check: OK');
  process.exitCode = bad.length ? 1 : 0;
}

if (args.includes('--estimate')) estimate(opt('--variant') ?? 'A');
if (opt('--fit')) fitReal(opt('--fit')!.split(','), opt('--base-file') ?? 'docs/steps_orig_base.json');

/** `--fit S0,S3`: on today's data (no weighting), each named stage's grind (in witness order, 0.5 steps, >= 1.0, no
 *  cap: D-S12) that puts its point closest to the base file's level; prints each stage's base, level and gold. */
function fitReal(stages: string[], baseFile: string): void {
  const base = new Map((JSON.parse(readFileSync(baseFile, 'utf8')).stages as BaseRow[]).map((b) => [b.stage, b]));
  const grind = new Map(fileGrind);
  const run = (): ReplayResult => replayCurve(ctx, trace, (s, g) => (s ? grind.get(s) ?? g : g));
  let r = run();
  for (const s of r.order.filter((x) => stages.includes(x))) {
    const b = base.get(s);
    if (!b || !Number.isFinite(b.level)) continue;
    let best = { g: grind.get(s)!, d: Infinity, rr: r };
    for (let g = 1; g <= 40.001; g += 0.5) {
      grind.set(s, g);
      const rr = run();
      const p = rr.points.get(s);
      if (!p) break;
      const d = Math.abs(p.level - b.level);
      if (d < best.d) best = { g, d, rr };
      if (p.level > b.level + 0.5) break;
    }
    grind.set(s, best.g);
    r = best.rr;
  }
  for (const s of ctx.world.quest.stages) {
    const b = base.get(s.id);
    const p = r.points.get(s.id);
    if (!b || !p || !Number.isFinite(b.level)) continue;
    const g = r.startGold.get(s.id);
    const dg = g !== undefined && b.startGold ? ` gold ${((g / b.startGold - 1) * 100).toFixed(1)} %` : '';
    const mark = stages.includes(s.id) ? ` grind ${s.grind} -> ${grind.get(s.id)}` : '';
    const out = Math.abs(p.level - b.level) > 0.5 ? ' OUT' : '';
    console.log(`${s.id} L${p.level.toFixed(2)} (base ${b.level.toFixed(2)}, ${(p.level - b.level).toFixed(2)})${out}${dg}${mark}`);
  }
}

function estimate(variant: string): void {
  const t = loadTravelTargets(root);
  const w = ctx.world.maps.get(ctx.world.worldMap)!;
  // 3.4 world factors: The original / today over each region's legs (Melmond - Crescent is exempt, ruled 2026-11-28)
  const LEG_REGION: Record<string, string> = {
    'cornelia-temple': 'a1', 'cornelia-pravoka': 'a1', 'cornelia-matoya': 'a1', 'pravoka-matoya': 'a1',
    'pravoka-elfheim': 'elf', 'elfheim-marsh': 'elf', 'elfheim-keep': 'elf', 'elfheim-dwarf': 'elf',
    'dwarf-melmond': 'earth', 'melmond-earth_cave': 'earth', 'melmond-giant_east': 'earth', 'giant_west-sarda': 'earth',
    'crescent-volcano': 'fire', 'crescent-ice': 'fire', 'onrac-waterfall': 'water',
  };
  const sum: Record<string, [number, number]> = {};
  for (const leg of t.legs) {
    const r = LEG_REGION[leg.id];
    if (!r) continue;
    const today = legSteps(ctx, leg).steps ?? leg.orig;
    sum[r] = [(sum[r]?.[0] ?? 0) + leg.orig, (sum[r]?.[1] ?? 0) + today];
  }
  const factor: Record<string, number> = { ordeal: 1 / 0.86, wind: 1 / 0.86 };
  for (const [r, [f, g]] of Object.entries(sum)) factor[r] = f / g;
  const PREFIX: Record<string, string> = { a1: 'a1', elf: 'elf', ert: 'earth', fir: 'fire', ord: 'ordeal', wat: 'water', wnd: 'wind' };
  const regionOf = (zoneId: string | undefined): string => PREFIX[(zoneId ?? 'a1').split('_')[0]] ?? 'a1';
  const zoneOf = (map: MapData, table: readonly EncounterEntry[]) => (map.encounterZones ?? []).find((z) => z.encounters === table);
  // dungeons: The original / today story and cells per dungeon, and every map's chance (table 4.3)
  const dmap = new Map<string, { story: number; cells: number; clear: number; todayCells: number }>();
  for (const d of t.dungeons) {
    if (d.id === 'earth_cave_vampire') continue;
    const f = dungeonFigures(ctx, d);
    for (const m of d.maps) {
      dmap.set(m, { story: f.story ? d.orig.story / f.story : 1, cells: f.cells ? d.orig.cells / f.cells : 1,
        clear: f.cells ? d.orig.clear / f.cells : 1, todayCells: f.cells });
    }
  }
  const chance = (map: MapData): number | undefined => t.chances.maps[map.id];
  // variant M: B (the clear tour) for the dungeons whose original-size exploration over-levels in variant A, A elsewhere
  const MIXED_B = new Set(t.dungeons.filter((d) => (opt('--b-dungeons') ?? 'marsh_cave,waterfall_cave,sea_shrine,mirage_sky')
    .split(',').includes(d.id)).flatMap((d) => d.maps));
  const NEW_TABLE: Record<string, string> = { 'waterfall-cave': 'wat_isles', 'giant-tunnel': 'ert_badlands' };
  const weights: ReplayWeights = {
    routeCell: (map, c, table) => {
      if (map.id === w.id) {
        const z = zoneOf(map, table);
        if (z && ['fir_sea', 'ert_sea'].includes(z.id)) return (c.mode === 'ship' ? 3 : 10) / 256;
        const p = c.mode === 'ship' ? 3 / 256 : c.mode === 'airship' ? 0 : 10 / 256;
        return p * factor[regionOf(z?.id)];
      }
      const ch = chance(map);
      if (ch === undefined) return 0;
      return (ch / 256) * (dmap.get(map.id)?.story ?? 1);
    },
    explore: (map, base) => {
      const ch = chance(map);
      if (ch === undefined) return base;
      const out = new Map<readonly EncounterEntry[], number>();
      const d = dmap.get(map.id);
      const scale = (cells: number): number => {
        if (!d) return cells;                                        // Cardia Deep (exempt): its own cells
        return variant === 'B' || (variant === 'M' && MIXED_B.has(map.id)) ? cells * d.clear : cells * Math.max(1, d.cells);
      };
      for (const [tab, n] of base) {
        const r = map.encounterRate ?? { min: 20, max: 30 };
        const z = zoneOf(map, tab);
        const rr = z?.encounterRate ?? r;
        out.set(tab, scale(n * (rr.min + rr.max) / 2) * ch / 256);
      }
      if (!base.size && NEW_TABLE[map.id] && ch > 0) {
        const z = (w.encounterZones ?? []).find((x) => x.id === NEW_TABLE[map.id])!;
        out.set(z.encounters, scale(d?.todayCells ?? 0) * ch / 256);
      }
      return out;
    },
  };
  const base = replayCurve(ctx, trace, (_s, g) => g);
  const grind = new Map(fileGrind);
  const fit: Array<{ stage: string; file: number; fitted: number; level: number; base: number; at: string;
    gold: number | null; baseGold: number | null; route: number; extra: number }> = [];
  const run = (): ReplayResult => replayCurve(ctx, trace, (s, g) => (s ? grind.get(s) ?? g : g), weights);
  let r = run();
  for (const s of r.order) {
    const bp = base.points.get(s);
    if (!bp || bp.at === 'assumed' || !ctx.world.stages.get(s)?.band) continue;   // no band (S31): not a target
    let best = { g: grind.get(s)!, d: Infinity, rr: r };
    for (let g = 1; g <= 30.001; g += 0.5) {
      grind.set(s, g);
      const rr = run();
      const p = rr.points.get(s);
      if (!p) break;
      const d = Math.abs(p.level - bp.level);
      if (d < best.d) best = { g, d, rr };
      if (p.level > bp.level + 0.5) break;
    }
    grind.set(s, best.g);
    r = best.rr;
  }
  for (const s of ctx.world.quest.stages) {
    const bp = base.points.get(s.id);
    const p = r.points.get(s.id);
    if (!bp || !p) continue;
    const route = r.route.get(s.id) ?? 0;
    fit.push({ stage: s.id, file: s.grind, fitted: grind.get(s.id)!, level: p.level, base: bp.level, at: p.at,
      gold: r.startGold.get(s.id) ?? null, baseGold: base.startGold.get(s.id) ?? null, route,
      extra: grind.get(s.id)! * route + (r.explore.get(s.id) ?? 0) - (s.grind * (base.route.get(s.id) ?? 0) + (base.explore.get(s.id) ?? 0)) });
  }
  console.log(`estimate variant ${variant}; world factors ${Object.entries(factor).map(([k, v]) => `${k} ${v.toFixed(2)}`).join(', ')}`);
  console.log('| Stage | Point | Base level | Fitted level | Δ | Grind today -> fitted | Start gold Δ | Route fights (x1) | Fights vs today |');
  console.log('|---|---|---|---|---|---|---|---|---|');
  for (const f of fit) {
    const dg = f.gold !== null && f.baseGold ? `${((f.gold / f.baseGold - 1) * 100).toFixed(0)} %` : '-';
    const flag = Math.abs(f.level - f.base) > 0.5 ? ' **OUT**' : '';
    console.log(`| ${f.stage} | ${f.at} | ${f.base.toFixed(2)} | ${f.level.toFixed(2)} | ${(f.level - f.base).toFixed(2)}${flag} | ${f.file} -> ${f.fitted}${f.fitted > 7 ? ' (cap)' : ''} | ${dg} | ${f.route.toFixed(1)} | ${f.extra >= 0 ? '+' : ''}${f.extra.toFixed(1)} |`);
  }
  if (opt('--json')) writeFileSync(opt('--json')!, `${JSON.stringify({ variant, factor, fit }, null, 1)}\n`);
}
