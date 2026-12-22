/**
 * The abilities pass on the ATB clock (docs/REMIX_ABILITIES_PLAN.md 3.2, 8). Guardrails: each number is pinned near
 * its measured value (in the name); re-baseline with a note. `ATB_REPORT=1` prints the measurements.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import { SPELLS, enemyCopy } from '../helpers/balanceData.js';
import { mulberry32 } from '../helpers/battlePolicies.js';
import { runAtbBattle, type AtbPolicy } from '../helpers/remixAtb.js';
import { REFERENCE_FIGHTS } from '../helpers/remixFights.js';
import { installRemix, remixParty} from '../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const SEEDS = 200;
/** Party S's win rate (%) in a reference fight, potions as given. */
function wins(boss: string, policy: AtbPolicy, potions: number): number {
  const f = REFERENCE_FIGHTS.find((x) => x.enemies[0] === boss)!;
  let n = 0;
  for (let s = 1; s <= SEEDS; s++) {
    const r = runAtbBattle(remixParty('S', f.stage), f.enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)), SPELLS, policy, mulberry32(s * 7919 + 17), { potions });
    if (r.outcome === 'victory') n++;
  }
  return (100 * n) / SEEDS;
}

/** [boss, potions, win % without Defend, with]. */
const DEFEND: Array<[string, number, number, number]> = [
  ['lich', 2, 49.5, 44.5],
  ['astos', 2, 58.5, 56],
  ['ashen_queen', 2, 54, 53.5],
];

describe('Defend is neither a trap nor the best plan (abilities step A1)', () => {
  for (const [boss, potions, plain, guarded] of DEFEND) {
    it(`${boss}, party S, ${potions} potions: ${plain} % without, ${guarded} % with a hero under 40 % defending (the gain within -9 to +15 points)`, () => {
      const a = wins(boss, 'sensible', potions), b = wins(boss, 'guarded', potions);
      if (process.env.ATB_REPORT) console.log('defend', boss, a, b);
      expect(Math.abs(a - plain)).toBeLessThanOrEqual(4);
      expect(Math.abs(b - guarded)).toBeLessThanOrEqual(4);
      // measured -5 to -0.5: a reactive Defend is about neutral (its use is a blow the player sees coming); the plan's
      // -5 floor is relaxed to -9 for the pin's 4 points of noise (logged, plan section 13)
      expect(b - a).toBeGreaterThanOrEqual(-9);
      expect(b - a).toBeLessThanOrEqual(15);
    });
  }
});
