/**
 * The original's travel targets (docs/STEPS_ORIG_PLAN.md 3.1-3.2, pass S1): the measurement on a hand-computed fixture, the tour
 * heuristic against brute force, and every `enforce: true` entry of assets/data/orig-travel.yaml on the real world.
 */
import { describe, it, expect } from 'vitest';
import { loadFixture } from '../fixtures/quest/loadFixture.js';
import { createQuestContext } from '../../src/progression/questProofs.js';
import { loadQuestWorld } from '../../src/progression/questData.js';
import { legSteps, stepWindow } from '../../src/progression/travelMeasure.js';
import { dungeonFigures, tourLength } from '../../src/progression/travelDungeon.js';
import { chanceMismatches, loadTravelTargets, travelRows } from '../../src/progression/travelTargets.js';

const TOL = { ratio: [0.85, 1.15] as [number, number], shortSteps: 6, shortBelow: 40, cellsMin: 0.8,
  chestsSlack: { ratio: 0.1, min: 1 } };

describe('travel measurement on the fixture (hand-computed)', () => {
  const ctx = createQuestContext(loadFixture('travel'));

  it('a leg walks round the rock column: 19 steps, 18 world steps at 1/16 = 1.125 battles, Manhattan 10', () => {
    const f = legSteps(ctx, { id: 'a-b', from: 'a', to: 'b', modes: ['walking'], orig: 19, enforce: true });
    expect(f.steps).toBe(19);
    expect(f.manhattan).toBe(10);
    expect(f.battles).toBeCloseTo(18 / 16, 9);
  });

  it('the dungeon: 93 cells, 2 chests, story 12 (0.3 battles), clear 17 + 5 = 22 (0.8 battles)', () => {
    const f = dungeonFigures(ctx, {
      id: 'site', maps: ['site', 'site2'], start: { map: 'site', entrance: 'in' }, goal: { boss: 'site2' },
      orig: { cells: 0, chests: 0, story: 0, clear: 0 }, enforce: true,
    });
    expect(f.cells).toBe(93);
    expect(f.chests).toBe(2);
    expect(f.story).toBe(12);
    expect(f.storyBattles).toBeCloseTo(6 / 20, 9);
    expect(f.clear).toBe(22);
    expect(f.clearBattles).toBeCloseTo(16 / 20, 9);
  });

  it('windows: the ratio window, and ±6 under 40 steps', () => {
    expect(stepWindow(65, TOL)).toEqual([55, 75]);
    expect(stepWindow(8, TOL)).toEqual([2, 14]);
  });
});

describe('tour heuristic', () => {
  /** Brute-force shortest open path from point 0 over every point. */
  function brute(dm: number[][]): number {
    const n = dm.length;
    let best = Infinity;
    const rec = (cur: number, left: number[], len: number): void => {
      if (!left.length) { best = Math.min(best, len); return; }
      for (const j of left) rec(j, left.filter((x) => x !== j), len + dm[cur][j]);
    };
    rec(0, Array.from({ length: n - 1 }, (_, i) => i + 1), 0);
    return best;
  }

  // The same heuristic measured the original's figures (phase 1's tour.py), so both sides are measured alike; it stays within 10 %
  // of the optimum on these grids.
  it('nearest neighbour + 2-opt is within 10 % of brute force on seeded 6-point grids', () => {
    let seed = 7;
    const rnd = (): number => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
    for (let run = 0; run < 25; run++) {
      const pts = Array.from({ length: 6 }, () => [Math.floor(rnd() * 20), Math.floor(rnd() * 20)]);
      const dm = pts.map((a) => pts.map((b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1])));
      const opt = brute(dm);
      expect(tourLength(dm).length).toBeGreaterThanOrEqual(opt);
      expect(tourLength(dm).length).toBeLessThanOrEqual(Math.ceil(opt * 1.1));
    }
  });
});

describe('orig-travel.yaml on the real world', () => {
  const root = process.cwd();
  const targets = loadTravelTargets(root);
  const ctx = createQuestContext(loadQuestWorld({ root }));

  it('every enforced leg and dungeon figure is in its window', () => {
    const bad = travelRows(ctx, targets).filter((r) => r.enforce && !r.ok)
      .map((r) => `${r.kind} ${r.id}: ${r.value} not in ${r.window.join('-')}`);
    expect(bad).toEqual([]);
  });

  it('every map\'s encounter chance matches its kind once the chances are enforced', () => {
    if (!targets.chances.enforce) return;
    expect(chanceMismatches(ctx, targets)).toEqual([]);
  });

  it('S1-5: no map rolls the legacy countdown; every map off the table is a quiet one (towns, castles, houses: 0)', () => {
    const bad: string[] = [];
    for (const [id, m] of ctx.world.maps) {
      const mm = m as { encounterChance?: number; encounterRate?: unknown };
      if (mm.encounterRate !== undefined) bad.push(`${id}: encounterRate`);
      if (mm.encounterChance === undefined) bad.push(`${id}: no encounterChance`);
      else if (id !== ctx.world.worldMap && !(id in targets.chances.maps) && mm.encounterChance !== 0) {
        bad.push(`${id}: encounterChance ${mm.encounterChance} off the table`);
      }
    }
    expect(bad).toEqual([]);
  });

  it('every leg names world entrances and every dungeon its maps', () => {
    const w = ctx.world.maps.get(ctx.world.worldMap)!;
    for (const l of targets.legs) {
      expect(w.entrances?.[l.from], l.from).toBeDefined();
      expect(w.entrances?.[l.to], l.to).toBeDefined();
    }
    for (const d of targets.dungeons) for (const m of d.maps) expect(ctx.world.maps.has(m), m).toBe(true);
  });
});
