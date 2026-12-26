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
import { installRemix, remixParty, type PartyKey, type Stage } from '../helpers/remixKits.js';
import { STAGE_STOCK } from '../helpers/remixItems.js';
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

interface Field { cap: number; ratio: number; seconds: number; wait: number; busy: number; win: number; items: number }
/** `SEEDS` formations of four from `enemyStage`'s pool against party `which` (R when absent) of `partyStage`, with the
 *  stage's bag (the balance pass of 2026-12-24; before it, 5 potions). `items`: uses a fight. */
function field(partyStage: Stage, enemyStage = partyStage, which: PartyKey = 'R'): Field {
  const ids = pool(enemyStage);
  const rate = { thief: [0, 0], war: [0, 0], hero: [0, 0], foe: [0, 0] };
  const runs: AtbRun[] = [];
  for (let s = 1; s <= SEEDS; s++) {
    const rng = mulberry32(s * 7919 + partyStage * 131 + enemyStage);
    const foes = Array.from({ length: 4 }, () => foe(ids[Math.floor(rng() * ids.length)]));
    const r = runAtbBattle(remixParty(which, partyStage), foes, SPELLS, 'sensible', rng, { stock: STAGE_STOCK[partyStage] });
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
    wait: r2(mean((r) => r.wait)), busy: r2(mean((r) => r.busy)), win: r2(mean((r) => (r.outcome === 'victory' ? 100 : 0))),
    items: r2(mean((r) => [...r.items.values()].reduce((a, b) => a + b, 0))) };
}

/** Measured: [stage, cap, hero per enemy action, median seconds]. Re-baselined at step B2: the thief's knife now recovers in
 *  0.85 of a fill, so the thief-per-warrior ratio is the agility cap (1.35 to 1.65 at B1c) times about 1 / 0.85; band 1.5 to 1.8.
 *  Re-baselined at step A2 (MP): the knight of stages 5 to 8 casts nothing in Remix, so every one of its turns is a swing with
 *  the heavy sword's recovery (before, RUSE and CURE turns shortened its mean); the band's top is 2.05 and the fights are
 *  shorter, since no turn goes to a knight's spell (abilities plan section 14). */
// Re-baselined at abilities step A5: the thief's Steal and the ninja's Assassinate have their own recoveries, the
// ranger's Aim a slow one (the cap moved inside its band).
// Re-baselined at the balance pass of 2026-12-24 (the stage's bag in place of 5 potions; the item step): was 1.73 / 1.16 / 16,
// 1.87 / 0.8 / 18.2, 1.98 / 1.03 / 16.3.
const ON_LEVEL: Array<[Stage, number, number, number]> = [[2, 1.72, 1.15, 16.2], [5, 1.79, 0.8, 18.5], [8, 1.96, 1.03, 16.3]];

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
const ATB_FIGHTS: Array<{ win: [number, number, number]; seconds: [number, number, number] }> = [
  // re-baselined at abilities step A3 (the `skilled` policy; boss HP refitted to it), A4a (Break and Shout in the policy)
  // A4b (Rage, Focus, Burst, Sentinel, Cover) and A5 (party R: Steal, Assassinate, Aim, Barrage, Steady); boss HP of
  // stages 5 to 8 raised 2026-12-23; A5b: fire rounds.
  // Re-baselined at the balance pass of 2026-12-24 (plan section 17): the parties carry the stage's bag and use it
  // (before: 5 potions, drunk only when no healer lived), and party N joins. Before, S / R: 99.5 / 100, 100 / 100,
  // 84.5 / 84.5, 100 / 98.5, 75 / 65.5, 84 / 65, 90 / 75.5, 81 / 65 % in 29 / 26, 23 / 17, 33 / 26, 15 / 16, 38 / 38,
  // 35 / 27, 47 / 48, 50 / 53 s.
  { win: [100, 100, 100], seconds: [30, 27, 23] }, { win: [100, 100, 100], seconds: [23, 17, 19] }, { win: [86.5, 83.5, 93], seconds: [39, 28, 31] },
  // The last three re-baselined at the boss refit of 2026-12-24 (the user's ruling on that pass: `bossHp` 5.4 at stage 5
  // and 3.6 at stages 6 to 8, `bossAttack` and `bossSpell` x1.12 at stages 5 to 8). With the bag and before the refit,
  // S / R / N: 95 / 87.5 / 89, 99 / 97.5 / 96, 97 / 90.5 / 88 % in 41 / 30 / 28, 48 / 50 / 44, 53 / 56 / 46 s.
  // Lich, party S re-baselined at the check of the bag against Matoya's brew (2026-12-25, plan section 17: Hi-Potions
  // 5 / 8 / 10 / 12 / 15 at stages 4 to 8, were 2 to 6): was 75.5 %. No other reference fight moved.
  { win: [100, 97.5, 100], seconds: [16, 19, 17] }, { win: [76, 72.5, 90], seconds: [43, 41, 37] }, { win: [92.5, 73, 80.5], seconds: [46, 32, 29] },
  { win: [93, 79.5, 78.5], seconds: [57, 59, 50] }, { win: [90, 68, 68.5], seconds: [60, 65, 52] },
];
describe('the reference fights on ATB with the bag of the stage, beside the turn-based reference (guardrails)', () => {
  REFERENCE_FIGHTS.forEach((f, i) => (['S', 'R', 'N'] as const).forEach((which, w) => {
    const pin = ATB_FIGHTS[i];
    it(`${f.name}, G${f.stage}, party ${which}: win ${pin.win[w]} %${which === 'N' ? '' : ` (turn-based ${f.win[which]} %)`}, ${pin.seconds[w]} s`, () => {
      let wins = 0;
      const secs: number[] = [], used = new Map<string, number>();
      let longest = 0;
      for (let s = 1; s <= SEEDS; s++) {
        const r = runAtbBattle(remixParty(which, f.stage), f.enemies.map(foe), SPELLS, 'skilled', mulberry32(s * 7919 + f.stage * 131), { stock: STAGE_STOCK[f.stage] });
        expect(r.outcome, `seed ${s}`).not.toBe('timeout');
        longest = Math.max(longest, r.seconds);
        for (const [id, n] of r.items) used.set(id, (used.get(id) ?? 0) + n);
        if (r.outcome === 'victory') { wins++; secs.push(r.seconds); }
      }
      const win = Math.round((1000 * wins) / SEEDS) / 10, seconds = Math.round(median(secs));
      if (REPORT) console.log(`fight ${i} ${which}`, win, seconds, 'longest', Math.round(longest), 'items a fight',
        ['potion', 'hi_potion', 'ether', 'phoenix_down'].map((id) => `${id} ${r2((used.get(id) ?? 0) / SEEDS)}`).join(', '));
      expect(Math.abs(win - pin.win[w]), `win ${win}`).toBeLessThanOrEqual(3);
      expect(Math.abs(seconds - pin.seconds[w]), `seconds ${seconds}`).toBeLessThanOrEqual(Math.max(5, pin.seconds[w] * 0.15));
      expect(longest, 'no boss fight exceeds 6 minutes').toBeLessThanOrEqual(360);
    });
  }));
});

/** The balance pass of 2026-12-24 (plan section 17): [stage, then win % / median seconds / item uses a fight for parties
 *  S, R and N] against four random enemies of the stage, `sensible`, the stage's bag. */
const EVERY_STAGE: Array<[Stage, ...number[]]> = [
  [1, 99.5, 19.7, 0.19, 100, 17.2, 0.54, 100, 17.4, 0.57],
  [2, 100, 14.6, 0.01, 100, 16.2, 0.25, 100, 12.7, 0.09],
  [3, 100, 22.7, 0.1, 100, 19, 0.38, 100, 18.9, 0.32],
  [4, 98.5, 25, 0.47, 100, 20.3, 0.4, 99.5, 20.3, 0.51],   // the bag after Matoya's brew (2026-12-25): was S 0.45 items; N 100 %, 0.41 items
  [5, 99.5, 21.7, 0.28, 100, 18.5, 0.4, 100, 19.1, 0.56],
  [6, 99.5, 24.1, 0.25, 100, 15.1, 0.14, 100, 20.4, 0.4],
  [7, 100, 22, 0.06, 100, 16.4, 0.09, 100, 19.7, 0.11],
  [8, 100, 23.1, 0.02, 100, 16.3, 0.08, 100, 20, 0.11],
];

describe('a random fight at every stage, parties S, R and N with the bag of the stage (guardrails)', () => {
  for (const [stage, ...pins] of EVERY_STAGE) (['S', 'R', 'N'] as const).forEach((which, w) => {
    const [win, seconds, items] = pins.slice(w * 3, w * 3 + 3);
    it(`G${stage}, party ${which}: wins ${win} %, ${seconds} s, ${items} items a fight`, () => {
      const f = field(stage, stage, which);
      if (REPORT) console.log(`every-stage G${stage} ${which}`, f.win, f.seconds, f.items);
      expect(Math.abs(f.win - win), `win ${f.win}`).toBeLessThanOrEqual(3);
      expect(Math.abs(f.seconds - seconds), `seconds ${f.seconds}`).toBeLessThanOrEqual(4);
      expect(Math.abs(f.items - items), `items ${f.items}`).toBeLessThanOrEqual(0.3);
    });
  });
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
