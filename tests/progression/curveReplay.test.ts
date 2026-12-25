/**
 * The curve replay (pass S1, docs/STEPS_ORIG_PLAN.md 3.4): with quest.yaml's grinds and the identity weighting,
 * `replayCurve` over `curveOf`'s trace gives curveOf's own points (level, kind) and start gold.
 */
import { describe, it, expect } from 'vitest';
import { loadQuestWorld } from '../../src/progression/questData.js';
import { createQuestContext } from '../../src/progression/questProofs.js';
import { attachLate, loadLateData } from '../../src/progression/questLateData.js';
import { curveOf } from '../../src/progression/questCurve.js';
import { replayCurve, type CurveTrace } from '../../src/progression/questCurveTrace.js';

describe('curve replay', () => {
  it('reproduces curveOf on the real world', () => {
    const root = process.cwd();
    const ctx = attachLate(createQuestContext(loadQuestWorld({ root }), { strict: true }), loadLateData(root, {}));
    const trace: CurveTrace = { events: [] };
    const plain = curveOf(ctx, { trace });   // the trace only records (one run; a second would double the time)
    const r = replayCurve(ctx, trace, (_s, g) => g);
    expect([...r.points.keys()].sort()).toEqual([...plain.points.keys()].sort());
    for (const [id, p] of plain.points) {
      expect(r.points.get(id)!.at, id).toBe(p.at);
      expect(r.points.get(id)!.level, id).toBeCloseTo(p.level, 9);
    }
    for (const [id, g] of plain.stageStartGold) expect(r.startGold.get(id), id).toBeCloseTo(g, 6);
  }, 120_000);
});
