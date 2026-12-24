/**
 * The two leg measurers agree (docs/STEPS_ORIG_PLAN.md 3.3): `world.py`'s `orig_legs` on the world source and the
 * verifier's `travelMeasure.legSteps` on the compiled world, within max(6, 5 %) steps. They differ only where the
 * compile adds what the source ground lacks (objects with `collide: alpha` block cells, the verifier steps across the
 * seam) and by a door cell at each end.
 */
import { describe, it, expect } from 'vitest';
import { execFileSync } from 'node:child_process';
import { loadQuestWorld } from '../../src/progression/questData.js';
import { createQuestContext } from '../../src/progression/questProofs.js';
import { legSteps } from '../../src/progression/travelMeasure.js';
import { loadTravelTargets } from '../../src/progression/travelTargets.js';

describe('orig_legs (source) and legSteps (compiled) agree', () => {
  it('every leg within max(6, 5 %) steps', () => {
    const code = 'import sys, json; sys.path.insert(0, "assets-src/tools/layouts"); sys.path.insert(0, "assets-src/tools"); '
      + 'import world; g, meta, b, doc, ch = world.build(); '
      + 'print(json.dumps({k: v["steps"] for k, v in ch["orig_legs"]["legs"].items()}))';
    const py = JSON.parse(execFileSync('python3', ['-I', '-c', code], { encoding: 'utf-8', maxBuffer: 1 << 26 }).trim().split('\n').pop()!) as Record<string, number | null>;
    const root = process.cwd();
    const ctx = createQuestContext(loadQuestWorld({ root }));
    const off: string[] = [];
    const t = loadTravelTargets(root);
    const exempt = new Set(t.exceptions.map((e) => e.leg));   // pass S1: a ruled exception is report-only (Melmond -
    for (const leg of t.legs.filter((l) => !exempt.has(l.id))) {   // Crescent's verifier way crosses the seam)
      const ts = legSteps(ctx, leg).steps;
      const p = py[leg.id];
      if (ts === null || p === null || p === undefined) { off.push(`${leg.id}: ts ${ts}, py ${p}`); continue; }
      if (Math.abs(ts - p) > Math.max(6, 0.05 * ts)) off.push(`${leg.id}: ts ${ts}, py ${p}`);
    }
    expect(off).toEqual([]);
  }, 120_000);
});
