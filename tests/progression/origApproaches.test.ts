/**
 * The original's approaches on the compiled world (docs/STEPS_ORIG_PLAN.md 5.3.5, D-S13): the verifier twin of `world.py`'s
 * `approaches` line. Every enforced leg of assets/data/orig-travel.yaml is in its window (check 1) and its last 8 steps
 * come from the original's side, or from the game's own side where the record names one (`side:`; `compiledSide:` where the
 * compiled objects turn the last steps, check 3). Check 4 (the
 * barrier is load-bearing) needs the spec's barrier cells and stays in `world.py` and `selftest_gates.py`.
 */
import { describe, it, expect } from 'vitest';
import { loadQuestWorld } from '../../src/progression/questData.js';
import { createQuestContext } from '../../src/progression/questProofs.js';
import { legSteps, stepWindow } from '../../src/progression/travelMeasure.js';
import { loadTravelTargets } from '../../src/progression/travelTargets.js';

describe('the original\'s approaches on the compiled world', () => {
  const root = process.cwd();
  const targets = loadTravelTargets(root);
  const ctx = createQuestContext(loadQuestWorld({ root }));
  const legs = targets.legs.filter((l) => l.enforce);

  it('every leg but the ruled exception is enforced', () => {
    const exempt = new Set(targets.exceptions.map((e) => e.leg));
    expect(targets.legs.filter((l) => !l.enforce).map((l) => l.id).sort()).toEqual([...exempt].sort());
  });

  it.each(legs.map((l) => [l.id, l]))('%s: in its window, entered from its side', (_id, leg) => {
    const f = legSteps(ctx, leg);
    const [lo, hi] = stepWindow(leg.orig, targets.tolerance);
    expect(f.steps, `${leg.id} steps`).not.toBeNull();
    expect(f.steps!).toBeGreaterThanOrEqual(lo);
    expect(f.steps!).toBeLessThanOrEqual(hi);
    expect(f.side, `${leg.id} side`).toBe(leg.compiledSide ?? leg.side ?? leg.origSide);
  });
});
