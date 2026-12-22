/**
 * The ATB rules file (docs/REMIX_ATB_CORE_PLAN.md 1.1): its checked read, the paces, the stage times, and `ref`
 * pinned to the reference party's agility.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { enemyPace, heroPace, readAtbRules, stageSeconds } from '../../../src/battle/remix/atbRules.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import { enemyCopy } from '../../helpers/balanceData.js';
import { installRemix, remixParty, type Stage } from '../../helpers/remixKits.js';
import { atbRules } from '../../helpers/remixAtb.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

describe('remix/atb.yaml', () => {
  it('reads, and a broken file is refused', () => {
    const r = atbRules();
    expect(r.busy).toBeGreaterThan(0);
    expect(() => readAtbRules(null)).toThrow(/atb.yaml/);
    expect(() => readAtbRules({ ...r, busy: 0 })).toThrow(/busy/);
    expect(() => readAtbRules({ ...r, ref: { 1: 5 } })).toThrow(/stage 2/);
    expect(() => readAtbRules({ ...r, stage: { ...r.stage, run: {} } })).toThrow(/stage.run/);
  });

  it('ref is party R\'s mean agility at each stage\'s level (invariant)', () => {
    const measured: Record<number, number> = {};
    for (let s = 1; s <= 8; s++) {
      const party = remixParty('R', s as Stage);
      measured[s] = Math.round((10 * party.reduce((sum, c) => sum + c.stats.agility, 0)) / party.length) / 10;
    }
    expect(atbRules().ref).toEqual(measured);
  });

  it('paces: a hero by agility ^ 0.45; an enemy by its stage, its own agility clamped; a boss by its tempo', () => {
    const r = atbRules();
    expect(heroPace(16, r)).toBeCloseTo(16 ** 0.45, 6);
    const goblin = remixEnemy(enemyCopy('goblin'), RemixWorld.rules);
    expect(goblin.atb).toEqual({ stage: 1, median: 9 });
    const ref = r.ref[1] ** 0.45;
    expect(enemyPace(goblin, r)).toBeCloseTo(ref * Math.min(1.4, Math.max(0.7, goblin.stats.agility / 9)) ** 0.45, 6);
    const quick = { ...goblin, stats: { ...goblin.stats, agility: 90 } }, slow = { ...goblin, stats: { ...goblin.stats, agility: 1 } };
    expect(enemyPace(quick, r)).toBeCloseTo(ref * 1.4 ** 0.45, 6);
    expect(enemyPace(slow, r)).toBeCloseTo(ref * 0.7 ** 0.45, 6);
    const garland = remixEnemy(enemyCopy('garland'), RemixWorld.rules);
    expect(garland.atb?.boss).toBe(true);
    expect(enemyPace(garland, r)).toBeCloseTo(ref, 6);
    expect(enemyPace({ ...garland, atb: { ...garland.atb!, tempo: 1.2 } }, r)).toBeCloseTo(ref * 1.2, 6);
  });

  it('stage times: the table of plan 1.4, in seconds', () => {
    const r = atbRules();
    const frames = (k: Parameters<typeof stageSeconds>[1], hits?: number): number => Math.round(stageSeconds(r, k, hits) * 60);
    expect([frames('heroFight'), frames('heroFight', 3), frames('heroFight', 9)]).toEqual([54, 66, 78]);
    expect([frames('enemyFight'), frames('enemyFight', 4)]).toEqual([54, 72]);
    expect(['single', 'revive', 'all', 'special', 'lost', 'run'].map((k) => frames(k as 'single'))).toEqual([66, 72, 84, 84, 30, 60]);
  });
});
