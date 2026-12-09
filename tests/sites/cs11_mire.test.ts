/**
 * Pass CS-3 (docs/CLASSIC_SITES_PLAN.md 4.3, 7.1 site 11, D-CS9; design sheet site_11.md, index Q10-Q11): the
 * Basilisk Mire. The solver's checks hold (the gaze never blocks, so the solver sees an open map). The lanes are the
 * mechanic, so their structure is pinned (the generalised test, tests/helpers/siteStructure.ts): each lane is the only
 * way on (blocked, the boss is lost); every lane cell has cover (a walkable cell outside every glare) within 5 steps;
 * every glare is a flagged hazard on its warden's blink (real time, never saved) and hurts 24 a step. RED: a way round
 * lane 1 (a causeway along its south water) keeps the boss with the lane blocked.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached, withCells } from '../helpers/siteStructure.js';
import type { MapData } from '../../src/types/index.js';
import { canEnter, type FieldState } from '../../src/systems/fieldRules.js';

const FEN = 'ert-basilisk-mire', TEMPLE = 'ert-basilisk-temple';
const WALK: FieldState = { flags: new Set(), items: new Set(), mode: 'walking', vehicles: [] };
const DEEP = ['boss:CS11_BOSS', 'chest:CHEST_CS11_COURT', 'anchor:cs11_anchor_druid'];

function laneCells(m: MapData, id: string): [number, number][] {
  const [x0, y0, x1, y1] = m.hazards!.find((h) => h.id === id)!.rects[0];
  const out: [number, number][] = [];
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) out.push([x, y]);
  return out;
}

describe('site cs11', () => {
  const base = siteInput('cs11');
  const fen = base.maps.get(FEN)!, temple = base.maps.get(TEMPLE)!;

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    expect(solveSite(base).failures).toEqual([]);
  });

  it('each lane is the only way on: blocked, the temple\'s boss is lost', () => {
    for (const [m, id] of [[fen, 'cs11_lane_1'], [fen, 'cs11_lane_2'], [fen, 'cs11_lane_3'], [temple, 'cs11_lane_4']] as const) {
      const mid = laneCells(m, id);
      expect(stillReached(withCells(base, m.id, [mid[Math.floor(mid.length / 2)]]), DEEP), id).toEqual([]);
    }
  });

  it('every lane cell has cover within 5 steps; every glare is a 24-HP hazard on its warden\'s blink', () => {
    for (const m of [fen, temple]) {
      const lit = new Set((m.hazards ?? []).flatMap((h) => laneCells(m, h.id).map(([x, y]) => `${x},${y}`)));
      for (const h of m.hazards ?? []) {
        expect(h.damage).toBe(24);
        expect((m.blinks ?? []).some((b) => b.flag === h.requiredFlag), h.id).toBe(true);
        for (const [x, y] of laneCells(m, h.id)) {
          let cover = Infinity;
          for (let cy = y - 5; cy <= y + 5; cy++) {
            for (let cx = x - 5; cx <= x + 5; cx++) {
              const d = Math.abs(cx - x) + Math.abs(cy - y);
              if (d <= 5 && !lit.has(`${cx},${cy}`) && canEnter(m, { x: cx, y: cy }, 'walking', WALK)) cover = Math.min(cover, d);
            }
          }
          expect(cover, `${m.id} ${h.id} (${x}, ${y})`).toBeLessThanOrEqual(5);
        }
      }
    }
  });

  it('RED: a way round lane 1 keeps the boss with the lane blocked', () => {
    const mid = laneCells(fen, 'cs11_lane_1');
    const blocked = withCells(base, FEN, [mid[Math.floor(mid.length / 2)]]);
    const row = mid[0][1] + 2;
    const round = withCells(blocked, FEN, Array.from({ length: mid.length + 2 }, (_, i) => [mid[0][0] - 1 + i, row] as [number, number]), true);
    expect(stillReached(round, DEEP).length).toBeGreaterThan(0);
  });
});
