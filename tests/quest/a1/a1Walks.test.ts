/**
 * Act 1's walks on the world source. Pass S1 (docs/STEPS_ORIG_PLAN.md D-S3, ruled 2026-11-28): the original's figures replace
 * NW-3's "within +-10 % of pass W" promise (pass W's 22 / 23 / 59 / 39, kept below as the record of the old world):
 * each of the four act-1 legs of `assets/data/orig-travel.yaml` (from the arrival to the door beside the target's
 * arrival, the bridge patch on) is inside its window from the original, as `world.py`'s `walks` line (`ORIG_WALKS`) checks.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { nw, steps, today, withBridge, type Src, type XY } from './nwA1.js';

function passW(s: Src): number[] {
  const E = s.entrances;
  const gate = s.patches.find((p) => p.id === 'north_bridge')!.cells[4];
  const rows: [XY, XY, boolean][] = [[E.cornelia, gate, false], [E.cornelia, E.temple, false],
    [gate, E.a1_pravoka, true], [gate, E.a1_matoya, true]];
  return rows.map(([a, [bx, by], on]) => steps(withBridge(s, on), a)[by][bx]);
}

interface Leg { id: string; from: string; to: string; orig: number }
const t = parse(readFileSync('assets/data/orig-travel.yaml', 'utf-8')) as {
  tolerance: { ratio: [number, number]; shortSteps: number; shortBelow: number }; legs: Leg[];
};
const ACT1 = ['cornelia-temple', 'cornelia-pravoka', 'cornelia-matoya', 'pravoka-matoya'];

describe("act 1's walks (pass S1: the original's windows)", () => {
  it("pass W's figures stay the record of the old world (22 / 23 / 59 / 39)", () => {
    expect(passW(today)).toEqual([22, 23, 59, 39]);
  });

  it.each(ACT1)('%s is inside its window from the original (arrival to the door, bridge on)', (id) => {
    const leg = t.legs.find((l) => l.id === id)!;
    const [lo, hi] = [Math.round(leg.orig * t.tolerance.ratio[0]), Math.round(leg.orig * t.tolerance.ratio[1])];
    const [bx, by] = nw.entrances[leg.to];
    const d = steps(withBridge(nw, true), nw.entrances[leg.from])[by][bx] + 1;   // the arrival -> its door
    expect(d, `${id}: ${d} steps, window ${lo}-${hi}`).toBeGreaterThanOrEqual(lo);
    expect(d).toBeLessThanOrEqual(hi);
  });
});
