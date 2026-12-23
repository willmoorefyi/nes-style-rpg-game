/**
 * The Remix ATB battle on the headless clock (docs/REMIX_ATB_CORE_PLAN.md 5, B1a.3 to B1a.6), measured 2026-12-22 at
 * `busy` 2.5 (step B1c: gauges join the lists in fill order, also during an action) with today's formulas and enemy HP (step B2 changes both). Guardrails: each number is pinned near its
 * measured value (in the name); re-baseline with a note when a pass means to move it. `ATB_REPORT=1` prints the
 * measurements.
 *
 * - The speed cap (A3): the thief's actions per warrior action, by time in play, in party R's on-level fights.
 * - Relative speed (A4): a hero's actions per enemy action on-level; the two cross-stage fights are reported only.
 * - Length: an on-level random formation of four; the reference fights, beside their turn-based win rates.
 *
 * Reported, not fitted (B2 retunes with the new formulas and enemy HP): the caster bosses are harder on ATB than
 * turn-based (Astos 52.5 / 31 % against 75.7 / 45.3 %, Lich 20 / 7 % against 56.7 / 22.3 %): a boss paces with party
 * R's mean agility, so it acts about 1.1 times for each hero action. A random fight at stages 2 and 8 is shorter than
 * the plan's 20 seconds (16.6 and 17.6): today's HP.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { installRemix, remixParty, type Stage } from '../helpers/remixKits.js';
import { mulberry32 } from '../helpers/battlePolicies.js';
import { ENEMIES, SPELLS, enemyCopy } from '../helpers/balanceData.js';
import { runAtbBattle, type AtbRun } from '../helpers/remixAtb.js';
import { REFERENCE_FIGHTS } from '../helpers/remixFights.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import type { RemixEnemyFile } from '../../src/types/remix.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const FILE = parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as RemixEnemyFile;
const REPORT = !!process.env.ATB_REPORT;
const SEEDS = 200;
const foe = (id: string) => remixEnemy(enemyCopy(id), RemixWorld.rules);
const r2 = (n: number): number => Math.round(n * 100) / 100;
const median = (xs: number[]): number => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)] ?? 0;

/** The random enemies of a stage (with the stage before when it has fewer than six kinds of its own). */
function pool(stage: number): string[] {
  const of = (s: number): string[] => Object.entries(FILE.enemies).filter(([, r]) => r.stage === s && !r.boss).map(([id]) => id);
  const mine = of(stage);
  return mine.length >= 6 ? mine : [...mine, ...of(stage - 1)];
}

interface Field { cap: number; ratio: number; seconds: number; wait: number; busy: number; win: number }
/** `SEEDS` formations of four from `enemyStage`'s pool against party R of `partyStage`. */
function field(partyStage: Stage, enemyStage = partyStage): Field {
  const ids = pool(enemyStage);
  const rate = { thief: [0, 0], war: [0, 0], hero: [0, 0], foe: [0, 0] };
  const runs: AtbRun[] = [];
  for (let s = 1; s <= SEEDS; s++) {
    const rng = mulberry32(s * 7919 + partyStage * 131 + enemyStage);
    const foes = Array.from({ length: 4 }, () => foe(ids[Math.floor(rng() * ids.length)]));
    const r = runAtbBattle(remixParty('R', partyStage), foes, SPELLS, 'sensible', rng, { potions: 5 });
    runs.push(r);
    for (const [id, t] of r.inPlay) {
      const n = r.actions.get(id) ?? 0;
      const rows = [id.startsWith('party') ? rate.hero : rate.foe, ...(id === 'party_0' ? [rate.war] : id === 'party_3' ? [rate.thief] : [])];
      for (const row of rows) { row[0] += n; row[1] += t; }
    }
  }
  const per = (x: number[]): number => x[0] / x[1];
  const mean = (f: (r: AtbRun) => number): number => runs.reduce((s, r) => s + f(r), 0) / runs.length;
  return { cap: r2(per(rate.thief) / per(rate.war)), ratio: r2(per(rate.hero) / per(rate.foe)), seconds: r2(median(runs.map((r) => r.seconds))),
    wait: r2(mean((r) => r.wait)), busy: r2(mean((r) => r.busy)), win: r2(mean((r) => (r.outcome === 'victory' ? 100 : 0))) };
}

/** Measured: [stage, cap, hero per enemy action, median seconds]. Re-baselined at step B2: the thief's knife now recovers in
 *  0.85 of a fill, so the thief-per-warrior ratio is the agility cap (1.35 to 1.65 at B1c) times about 1 / 0.85; band 1.5 to 1.8.
 *  Re-baselined at step A2 (MP): the knight of stages 5 to 8 casts nothing in Remix, so every one of its turns is a swing with
 *  the heavy sword's recovery (before, RUSE and CURE turns shortened its mean); the band's top is 2.05 and the fights are
 *  shorter, since no turn goes to a knight's spell (abilities plan section 14). */
// Re-baselined at abilities step A5: the thief's Steal and the ninja's Assassinate have their own recoveries, the
// ranger's Aim a slow one (the cap moved inside its band).
const ON_LEVEL: Array<[Stage, number, number, number]> = [[2, 1.73, 1.16, 16], [5, 1.87, 0.8, 18.2], [8, 1.98, 1.03, 16.3]];

describe('ATB on-level fights, party R against four random enemies of its stage (guardrails)', () => {
  for (const [stage, cap, ratio, seconds] of ON_LEVEL) {
    it(`G${stage}: thief per warrior action ${cap} (the cap with the knife's recovery, 1.5 to 2.05), hero per enemy action ${ratio}, ${seconds} s`, () => {
      const f = field(stage);
      if (REPORT) console.log(`on-level G${stage}`, JSON.stringify(f));
      expect(Math.abs(f.cap - cap), `cap ${f.cap}`).toBeLessThanOrEqual(0.05);
      expect(f.cap).toBeGreaterThanOrEqual(1.5);
      expect(f.cap).toBeLessThanOrEqual(2.05);
      expect(Math.abs(f.ratio - ratio), `ratio ${f.ratio}`).toBeLessThanOrEqual(0.1);
      expect(Math.abs(f.seconds - seconds), `seconds ${f.seconds}`).toBeLessThanOrEqual(4);
      expect(f.wait, 'mean wait in the queue').toBeLessThanOrEqual(2.5);
    });
  }

  it('cross-stage fights are not tuned (user, 2026-12-21): level 34 in a stage-2 area and level 6 against stage 7 both finish', () => {
    const strong = field(8, 2), weak = field(2, 7);
    if (REPORT) console.log('cross-stage 34 at G2', JSON.stringify(strong), 'L6 at G7', JSON.stringify(weak));
    expect(strong.win).toBe(100);
    expect(strong.ratio).toBeGreaterThan(weak.ratio);
  });
});

/** Measured on ATB: win rate (%) and median seconds of a win, parties S and R, in REFERENCE_FIGHTS' order. Re-baselined at
 *  step B2 (the formulas, boss HP by stage, Lich at tempo 0.5), at B3b (the types) and at step B4 (rows: the rear heroes take
 *  half of a melee blow, so Lich rose from 26.5 / 47.5 and the Ashen Queen's party R from 71) and at step B5 (the heroes' side: percentage armour and ward,
 *  the boss tables, Lich at tempo 0.55; party S sits at the low edge of each band and party R, with three ranged heroes in the rear, above it; then the rear takes 0.7 of
 *  a strike, the user's ruling of 2026-12-22, and stage 5 and 8 bosses were eased to 2.5 and 6.2); the turn-based number beside each is a reference, not a target. */
const ATB_FIGHTS: Array<{ win: [number, number]; seconds: [number, number] }> = [
  // re-baselined at abilities step A3 (the `skilled` policy; boss HP refitted to it), A4a (Break and Shout in the policy)
  // A4b (Rage, Focus, Burst, Sentinel, Cover) and A5 (party R: Steal, Assassinate, Aim, Barrage, Steady)
  { win: [99.5, 100], seconds: [29, 26] }, { win: [100, 100], seconds: [23, 17] }, { win: [84.5, 84.5], seconds: [33, 26] },
  { win: [100, 98.5], seconds: [15, 16] }, { win: [75, 65.5], seconds: [38, 38] }, { win: [84, 65], seconds: [35, 27] },
  { win: [90, 75.5], seconds: [47, 48] }, { win: [81, 65], seconds: [50, 53] },   // boss HP of stages 5 to 8 raised 2026-12-23; A5b: fire rounds
];

describe('the reference fights on ATB, beside the turn-based reference (guardrails)', () => {
  REFERENCE_FIGHTS.forEach((f, i) => (['S', 'R'] as const).forEach((which, w) => {
    const pin = ATB_FIGHTS[i];
    it(`${f.name}, G${f.stage}, party ${which}: win ${pin.win[w]} % (turn-based ${f.win[which]} %), ${pin.seconds[w]} s`, () => {
      let wins = 0;
      const secs: number[] = [];
      let longest = 0;
      for (let s = 1; s <= SEEDS; s++) {
        const r = runAtbBattle(remixParty(which, f.stage), f.enemies.map(foe), SPELLS, 'skilled', mulberry32(s * 7919 + f.stage * 131), { potions: 5 });
        expect(r.outcome, `seed ${s}`).not.toBe('timeout');
        longest = Math.max(longest, r.seconds);
        if (r.outcome === 'victory') { wins++; secs.push(r.seconds); }
      }
      const win = Math.round((1000 * wins) / SEEDS) / 10, seconds = Math.round(median(secs));
      if (REPORT) console.log(`fight ${i} ${which}`, win, seconds, 'longest', Math.round(longest));
      expect(Math.abs(win - pin.win[w]), `win ${win}`).toBeLessThanOrEqual(3);
      expect(Math.abs(seconds - pin.seconds[w]), `seconds ${seconds}`).toBeLessThanOrEqual(Math.max(5, pin.seconds[w] * 0.15));
      expect(longest, 'no boss fight exceeds 6 minutes').toBeLessThanOrEqual(360);
    });
  }));
});

describe('every phased boss without a form chain completes a fight on ATB', () => {
  const phased = ENEMIES.filter((e) => e.bossPhases?.length && !e.formOf && !e.bossPhases.some((p) => p.form));
  it(`${phased.length} bosses: each fight ends in a victory or a defeat, and no phase line is said twice (invariant)`, () => {
    for (const boss of phased) {
      const stage = FILE.enemies[boss.id].stage as Stage;
      for (let s = 1; s <= 5; s++) {
        const r = runAtbBattle(remixParty('S', stage), [foe(boss.id)], SPELLS, 'skilled', mulberry32(s * 31 + stage), { potions: 5 });
        expect(['victory', 'defeat'], `${boss.id} seed ${s}`).toContain(r.outcome);
        for (const p of boss.bossPhases ?? []) {
          if (p.message) expect(r.log.filter((l) => l === p.message).length, `${boss.id}: ${p.message}`).toBeLessThanOrEqual(1);
        }
      }
    }
  });
});
