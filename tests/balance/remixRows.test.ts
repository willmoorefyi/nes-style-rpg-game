/**
 * Step B4 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 5 and 13): what stagger and the rows are worth. Stagger: the enemies'
 * actions a second against a party that holds the type's key, with the rule on and off, on sparring foes (steady
 * rates). Rows: the damage a rear hero takes beside a front one. `ATB_REPORT=1` prints the numbers. Guardrails:
 * re-baseline with a note.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { SPELLS } from '../helpers/balanceData.js';
import { mulberry32 } from '../helpers/battlePolicies.js';
import { runAtbBattle } from '../helpers/remixAtb.js';
import { installRemix, remixMember, remixParty, type Stage } from '../helpers/remixKits.js';
import { SPAR_SECONDS, sparring } from '../helpers/remixSpar.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const REPORT = !!process.env.ATB_REPORT;
const SEEDS = Number(process.env.ATB_SEEDS ?? 12);

/** The enemies' actions a second over `SEEDS` sparring fights of party R (its hunter with a bow) against `count` of `id`. */
function enemyRate(id: string, count: number, stage: Stage): number {
  let n = 0, t = 0;
  for (let s = 1; s <= SEEDS; s++) {
    const party = remixParty('R', stage);
    party[2] = remixMember('hunter', stage, 2, { families: ['bow'] });
    const r = runAtbBattle(party, Array.from({ length: count }, () => sparring(id)), SPELLS, 'careless', mulberry32(s * 4421 + stage), { potions: 0, maxSeconds: SPAR_SECONDS });
    for (let i = 0; i < count; i++) { n += r.actions.get(`enemy_${i}`) ?? 0; t += r.inPlay.get(`enemy_${i}`) ?? 0; }
  }
  return n / t;
}
/** The share of the enemies' actions stagger takes: 1 - the rate with the rule over the rate without it. */
function staggerCost(id: string, count: number, stage: Stage): number {
  const battle = RemixWorld.rules!.battle!, rule = battle.stagger;
  const on = enemyRate(id, count, stage);
  battle.stagger = undefined;
  try { return 1 - on / enemyRate(id, count, stage); } finally { battle.stagger = rule; }
}

/** Measured at abilities step A1b (the stagger as a delay: 3.6 s, a boss 0.4 s), 12 seeds. At B4 (gauge points) these
 *  were 4.5, 1.4 and 7.2 %. */
const MEASURED: Record<string, number> = { gargoyle: 0.133, scorpion: 0.041, moon_sentinel: 0.054 };

describe('stagger (guardrails)', () => {
  // the abilities plan's bands (3.3): 10 to 18 % of a random enemy's actions, 5 to 9 % of a boss's. The scorpions sit
  // under theirs: only the musket is their key and it reloads between shots (pinned, abilities plan section 13)
  const CASES: Array<[string, string, number, Stage, number, number]> = [
    ['three gargoyles (swift; the bow and the musket)', 'gargoyle', 3, 3, MEASURED.gargoyle, 0.18],
    ['three scorpions (armoured; the musket)', 'scorpion', 3, 3, MEASURED.scorpion, 0.18],
    ['the Moon Sentinel (a swift boss)', 'moon_sentinel', 1, 3, MEASURED.moon_sentinel, 0.09],
  ];
  for (const [name, id, count, stage, measured, bound] of CASES) {
    it(`${name}: stagger takes ${Math.round(measured * 1000) / 10} % of their actions (bound ${Math.round(bound * 1000) / 10} %)`, () => {
      const cost = staggerCost(id, count, stage);
      if (REPORT) console.log(`stagger ${id} x${count} G${stage}: ${(cost * 100).toFixed(1)} %`);
      expect(cost).toBeLessThanOrEqual(bound + 0.01);
      expect(Math.abs(cost - measured)).toBeLessThanOrEqual(0.03);
    });
  }
  it('a party with no key of the type takes none (invariant)', () => {
    const battle = RemixWorld.rules!.battle!, rule = battle.stagger;
    const run = () => {
      const party = ['warrior', 'monk', 'white_mage'].map((c, i) => remixMember(c, 3, i));
      const r = runAtbBattle(party, [sparring('gargoyle'), sparring('gargoyle')], SPELLS, 'careless', mulberry32(99), { potions: 0, maxSeconds: 60 });
      return [r.actions.get('enemy_0'), r.actions.get('enemy_1')];
    };
    const on = run();
    battle.stagger = undefined;
    try { expect(run()).toEqual(on); } finally { battle.stagger = rule; }
  });
});
