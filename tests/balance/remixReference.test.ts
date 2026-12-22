/**
 * The turn-based Remix reference (docs/REMIX_ATB_CORE_PLAN.md 4.5), recorded 2026-12-21 before the ATB battle: eight
 * boss fights with the reference parties S and R of their gear stage (tests/helpers/remixKits.ts), Remix enemies
 * (HP x1.5, damage x1.15), the sensible policy, five potions, 300 seeds. The ATB battle (B1a) and the new formulas (B2)
 * are judged against these numbers. Guardrails: each win rate is pinned within 3 points of its measured value (in the
 * name); re-baseline with a note when a pass means to move it.
 *
 * Re-baselined 2026-12-21 (step B1a): the enemies now use their data `ai` (their spells), as the battle scene gives it
 * to them; the first recording had none (the classic balance harness never attached it), so its caster bosses only
 * fought: Astos 99.7 / 92.7 -> 75.7 / 45.3 %, Lich 86.3 / 57 -> 56.7 / 22.3 %, the Ashen Queen 96.7 / 83 -> 99.7 / 93.3 %.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { installRemix, remixParty } from '../helpers/remixKits.js';
import { mulberry32, runBattle } from '../helpers/battlePolicies.js';
import { SPELLS, enemyCopy } from '../helpers/balanceData.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { REFERENCE_FIGHTS, type ReferenceFight } from '../helpers/remixFights.js';

const SEEDS = 300;

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

function measure(f: ReferenceFight, which: 'S' | 'R'): { win: number; rounds: number } {
  let wins = 0;
  const rounds: number[] = [];
  for (let s = 1; s <= SEEDS; s++) {
    const rng = mulberry32(s * 7919 + f.stage * 131);
    const foes = f.enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules));
    const r = runBattle(remixParty(which, f.stage), foes, SPELLS, 'sensible', rng, { potions: { n: 5 }, enemyAi: true });
    if (r.outcome === 'victory') { wins++; rounds.push(r.rounds); }
  }
  rounds.sort((a, b) => a - b);
  return { win: Math.round((1000 * wins) / SEEDS) / 10, rounds: rounds[Math.floor(rounds.length / 2)] ?? 0 };
}

describe('the turn-based Remix reference (guardrails)', () => {
  for (const f of REFERENCE_FIGHTS) for (const which of ['S', 'R'] as const) {
    it(`${f.name}, G${f.stage}, party ${which}: win ${f.win[which]} %, ${f.rounds[which]} rounds`, () => {
      const m = measure(f, which);
      if (process.env.ATB_REPORT) console.log(`ref ${f.name} ${which}`, m.win, m.rounds);
      expect(Math.abs(m.win - f.win[which]), `win ${m.win}`).toBeLessThanOrEqual(3);
      expect(Math.abs(m.rounds - f.rounds[which]), `rounds ${m.rounds}`).toBeLessThanOrEqual(2);
    });
  }
});
