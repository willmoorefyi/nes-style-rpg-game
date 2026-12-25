/**
 * Step B6 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 14): the Chaos fight on the Remix ATB machine against the mode plan's
 * Chaos row (REMIX_MODE_PLAN.md 12): party S of the Remix kits at stage 8 and level 40 with stage 8's bag, 400 seeds a policy. Guardrails:
 * each number is pinned near its measured value (in the name); re-baseline with a note. `ATB_REPORT=1` prints them.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { CHAOS_FORMS, type ChaosPolicy } from '../helpers/chaosBattle.js';
import { runChaosAtb, type ChaosAtbRun } from '../helpers/remixChaos.js';
import { installRemix } from '../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const SEEDS = 400;
const median = (xs: number[]): number => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)] ?? 0;
const cache = new Map<ChaosPolicy, ChaosAtbRun[]>();
function runs(policy: ChaosPolicy): ChaosAtbRun[] {
  let r = cache.get(policy);
  if (!r) {
    r = Array.from({ length: SEEDS }, (_, i) => runChaosAtb(i + 1, policy));
    cache.set(policy, r);
    if (process.env.ATB_REPORT) {
      const all = r, wins = all.filter((x) => x.win);
      console.log(policy, 'win %', (100 * wins.length) / SEEDS, 'party turns', median(wins.map((x) => x.partyTurns)), 'seconds', median(wins.map((x) => x.seconds)).toFixed(1),
        'acts', CHAOS_FORMS.map((f) => median(wins.map((x) => x.acts.get(f) ?? 0))).join('/'),
        'twice %', (100 * wins.filter((x) => CHAOS_FORMS.every((f) => (x.acts.get(f) ?? 0) >= 2)).length) / Math.max(1, wins.length),
        'items a fight', ['potion', 'hi_potion', 'ether', 'phoenix_down'].map((id) => `${id} ${(all.reduce((n, x) => n + (x.items.get(id) ?? 0), 0) / SEEDS).toFixed(2)}`).join(', '));
    }
  }
  return r;
}

/** [policy, win % measured, median party turns of a win, median seconds of a win]. */
const MEASURED: Array<[ChaosPolicy, number, number, number]> = [
  // re-baselined at abilities step A4b (the party rages and focuses: a shorter fight, a few points riskier) and at the
  // balance pass of 2026-12-24 (the party carries stage 8's bag and uses it; before: no items, 86.75 % / 56 / 85 s and
  // 71 % / 56 / 86 s)
  // The boss refit of 2026-12-24 (stage 8's `bossHp` 3.6, `bossAttack` and `bossSpell` x1.12) does not reach Chaos: the
  // forms' own factors moved against it (remix_enemy_types.py OWN)
  ['typical', 93, 58, 87],
  // a point under the plan's [85, 98] band: the policy heals at 30 % only and opens the bag late (logged, plan section 17)
  ['aggressive', 84.25, 59, 90],
];

describe('the Chaos fight on ATB (step B6)', () => {
  for (const [policy, win, turns, seconds] of MEASURED) {
    it(`${policy}: wins ${win} % (within 4 points), median ${turns} party turns (within 4; the plan's 60 within 20 %), ${seconds} s`, () => {
      const r = runs(policy), wins = r.filter((x) => x.win);
      expect(Math.abs((100 * wins.length) / SEEDS - win)).toBeLessThanOrEqual(4);
      expect(Math.abs(median(wins.map((x) => x.partyTurns)) - turns)).toBeLessThanOrEqual(4);
      expect(median(wins.map((x) => x.partyTurns))).toBeGreaterThanOrEqual(48);
      expect(median(wins.map((x) => x.partyTurns))).toBeLessThanOrEqual(72);
      expect(Math.abs(median(wins.map((x) => x.seconds)) - seconds)).toBeLessThanOrEqual(8);
    });

    // re-baselined at abilities step A4b: 96 % measured (was 99 %; Rage, Focus and Burst shorten each form), the floor 93 %
    it(`${policy}: every form acts at least twice in 93 % of wins`, () => {
      const wins = runs(policy).filter((x) => x.win);
      const twice = wins.filter((x) => CHAOS_FORMS.every((f) => (x.acts.get(f) ?? 0) >= 2)).length;
      expect(twice / wins.length).toBeGreaterThanOrEqual(0.93);
    });

    it(`${policy}: invariant: the forms come in chain order, each with its arrival turn, and the crack is said before the Core`, () => {
      for (const x of runs(policy)) {
        expect(x.formOrder).toEqual(CHAOS_FORMS.slice(0, x.formOrder.length));
        expect(x.arrivals).toBe(x.formOrder.length - 1);
        if (x.reachedF4) expect(x.crackBeforeF4).toBe(true);
      }
    });
  }
});
