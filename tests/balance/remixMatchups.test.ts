/**
 * Step B2 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 3): the hero-against-enemy numbers of the Remix battle, per action and per
 * second. Per action is pure (the expected damage of one Fight against a plain enemy); per second multiplies it by the
 * hero's measured actions a second in on-level ATB fights. `ATB_REPORT=1` prints the tables; the asserts are guardrails.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { atStage, remixEnemy } from '../../src/data/remix/remixBattle.js';
import { SPELLS, enemyCopy } from '../helpers/balanceData.js';
import { mulberry32 } from '../helpers/battlePolicies.js';
import { runAtbBattle } from '../helpers/remixAtb.js';
import { pool, rateRatio } from '../helpers/remixSpar.js';
import { PARTY_R, PARTY_S, STAGE_LEVEL, installRemix, remixParty, swing, type Stage } from '../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const REPORT = !!process.env.ATB_REPORT;
const foe = (id: string) => remixEnemy(enemyCopy(id), RemixWorld.rules);
const r2 = (n: number): number => Math.round(n * 100) / 100;
const STAGES: Stage[] = [1, 2, 3, 4, 5, 6, 7, 8];
const SEEDS = Number(process.env.ATB_SEEDS ?? 60);

export interface Row { cls: string; weapon: string; perAction: number; rate: number; perSecond: number }
/** One party's rows at a stage: each hero's expected Fight, actions a second in play, and the product, over the first hero's (the warrior line). */
export function rows(which: 'S' | 'R', stage: Stage): { rows: Row[]; seconds: number; hpMean: number; kills: number } {
  const ids = pool(stage);
  const acts = new Map<string, number>(), time = new Map<string, number>();
  const secs: number[] = [];
  let hp = 0, n = 0;
  for (let s = 1; s <= SEEDS; s++) {
    const rng = mulberry32(s * 7919 + stage * 131);
    const foes = Array.from({ length: 4 }, () => foe(ids[Math.floor(rng() * ids.length)]));
    for (const f of foes) { hp += f.stats.hp; n++; }
    const r = runAtbBattle(remixParty(which, stage), foes, SPELLS, 'careless', rng, { potions: 0 });
    secs.push(r.seconds);
    for (const [id, t] of r.inPlay) { acts.set(id, (acts.get(id) ?? 0) + (r.actions.get(id) ?? 0)); time.set(id, (time.get(id) ?? 0) + t); }
  }
  const party = remixParty(which, stage);
  const raw = party.map((c, i) => {
    const rate = (acts.get(`party_${i}`) ?? 0) / Math.max(1e-9, time.get(`party_${i}`) ?? 0);
    return { cls: c.classData.id, weapon: c.getEquipped('weapon')?.id ?? '-', perAction: swing(c), rate, perSecond: swing(c) * rate };
  });
  const base = raw[0];
  const meanSwing = raw.reduce((x, r) => x + r.perAction, 0) / raw.length;
  return { rows: raw.map((r) => ({ ...r, perAction: r2(r.perAction / base.perAction), rate: r2(r.rate), perSecond: r2(r.perSecond / base.perSecond) })),
    seconds: r2(secs.sort((a, b) => a - b)[Math.floor(secs.length / 2)]), hpMean: Math.round(hp / n), kills: r2(hp / n / meanSwing) };
}

describe('the match-up table against plain enemies (report)', () => {
  it('prints each hero per action and per second, by stage', () => {
    if (!REPORT) return;
    for (const which of ['S', 'R'] as const) {
      for (const stage of STAGES) {
        const t = rows(which, stage);
        const sw = swing(remixParty(which, stage)[0]);
        console.log(`${which} G${stage} L${STAGE_LEVEL[stage]} warrior swing ${Math.round(sw)} | enemy HP ${t.hpMean}, ${t.kills} mean swings to kill, fight ${t.seconds} s\n`
          + t.rows.map((r) => `   ${r.cls.padEnd(14)} ${r.weapon.padEnd(18)} act ${String(r.perAction).padEnd(5)} rate ${String(r.rate).padEnd(5)} /s ${r.perSecond}`).join('\n'));
      }
    }
    expect(PARTY_S.length + PARTY_R.length).toBe(10);
  });

  it('prints the random fights by stage (the sensible policy): median seconds, wins, hero actions to kill an enemy', () => {
    if (!REPORT) return;
    for (const which of ['S', 'R'] as const) {
      console.log(which + ' ' + STAGES.map((stage) => {
        const ids = pool(stage);
        const secs: number[] = [];
        let wins = 0, acts = 0, foes = 0;
        for (let s = 1; s <= SEEDS; s++) {
          const rng = mulberry32(s * 7919 + stage * 131);
          const r = runAtbBattle(remixParty(which, stage), Array.from({ length: 4 }, () => foe(ids[Math.floor(rng() * ids.length)])), SPELLS, 'sensible', rng, { potions: 5 });
          secs.push(r.seconds);
          if (r.outcome === 'victory') wins++;
          for (const [id, n] of r.actions) if (id.startsWith('party')) acts += n;
          foes += 4 - r.machine.livingEnemies.length;
        }
        return `G${stage} ${Math.round(secs.sort((a, b) => a - b)[Math.floor(secs.length / 2)])}s ${Math.round((100 * wins) / SEEDS)}% ${r2(acts / Math.max(1, foes))}/kill`;
      }).join(' | '));
    }
  });

  it('prints the black mage\'s damage spells per target over the warrior\'s swing, by stage', () => {
    if (!REPORT) return;
    const battle = RemixWorld.rules?.battle;
    if (!battle) throw new Error('no battle rules');
    for (const stage of STAGES) {
      const [war, , , , mage] = remixParty('R', stage);
      const sw = swing(war);
      const row = mage.getLearnedSpells().map((l) => SPELLS.find((x) => x.id === l.spellId)).filter((x) => x?.effect === 'damage').map((x) => {
        const e = battle.spellPower?.[x!.id] ?? x!.power ?? 20;
        const dmg = 1.5 * e * (1 + mage.stats.intelligence / battle.intScale) * (100 / (100 + atStage(battle.types.plain.ward, stage)));
        return `${x!.id}${x!.targeting === 'all' ? '*' : ''} ${Math.round(dmg)} (${r2(dmg / sw)})`;
      });
      console.log(`G${stage} L${mage.level} INT ${mage.stats.intelligence} swing ${Math.round(sw)}: ${row.join(', ')}`);
    }
  });
});

/** The black mage's expected damage to one plain enemy with `id`, over the warrior's swing (party R at `stage`). */
function spellShare(stage: Stage, id: string): number {
  const b = RemixWorld.rules!.battle!;
  const [war, , , , mage] = remixParty('R', stage);
  const sp = SPELLS.find((x) => x.id === id)!;
  return r2(1.5 * (b.spellPower?.[id] ?? sp.power ?? 20) * (1 + mage.stats.intelligence / b.intScale) * (100 / (100 + atStage(b.types.plain.ward, stage))) / swing(war));
}

describe('step B2 bands at stages 2, 5 and 8 (guardrails: re-baseline with a note)', () => {
  /** Measured, party R against four random plain enemies, the sensible policy: [stage, median seconds, hero actions per kill].
   *  Re-baselined at step A2 (MP): the Remix knight and ninja cast nothing, so no hero turn goes to RUSE or a weak CURE. */
  const FIGHTS: Array<[Stage, number, number]> = [[2, 15, 2.77], [5, 17, 2.53], [8, 18, 2.53]];
  for (const [stage, seconds, perKill] of FIGHTS) {
    it(`G${stage}: a random fight lasts ${seconds} s and an enemy falls to ${perKill} hero actions (2 to 4), won 95 % or more`, () => {
      const ids = pool(stage);
      const secs: number[] = [];
      let wins = 0, acts = 0, foes = 0;
      for (let s = 1; s <= SEEDS; s++) {
        const rng = mulberry32(s * 7919 + stage * 131);
        const r = runAtbBattle(remixParty('R', stage), Array.from({ length: 4 }, () => foe(ids[Math.floor(rng() * ids.length)])), SPELLS, 'sensible', rng, { potions: 5 });
        secs.push(r.seconds);
        if (r.outcome === 'victory') wins++;
        for (const [id, n] of r.actions) if (id.startsWith('party')) acts += n;
        foes += 4 - r.machine.livingEnemies.length;
      }
      const sec = Math.round(secs.sort((a, b) => a - b)[Math.floor(secs.length / 2)]), kill = r2(acts / Math.max(1, foes));
      if (REPORT) console.log(`band G${stage}`, sec, kill, wins / SEEDS);
      expect(Math.abs(sec - seconds), `seconds ${sec}`).toBeLessThanOrEqual(4);
      expect(Math.abs(kill - perKill), `per kill ${kill}`).toBeLessThanOrEqual(0.4);
      expect(kill).toBeGreaterThanOrEqual(2);
      expect(kill).toBeLessThanOrEqual(4);
      expect(wins / SEEDS).toBeGreaterThanOrEqual(0.95);
    });
  }

  /** Measured against sparring foes: [family, home line, stage, actions a second over the warrior's]. */
  const RATES: Array<[string, string, Stage, number]> = [
    ['musket', 'arquebusier', 2, 0.54], ['musket', 'arquebusier', 5, 0.72], ['musket', 'arquebusier', 8, 0.73],
    ['crossbow', 'hunter', 2, 0.59], ['crossbow', 'hunter', 5, 0.77], ['crossbow', 'hunter', 8, 0.86],
    ['knife', 'thief', 2, 1.52], ['knife', 'thief', 5, 1.73], ['knife', 'thief', 8, 1.6],
    ['axe', 'barbarian', 2, 0.86], ['axe', 'barbarian', 5, 0.9], ['axe', 'barbarian', 8, 0.93],
  ];
  for (const [family, home, stage, rate] of RATES) {
    it(`G${stage}: a ${home} with a ${family} acts ${rate} times for the warrior's once`, () => {
      const r = rateRatio(home, { families: [family] }, stage, 4);
      if (REPORT) console.log(`rate ${family} G${stage} ${r.weapon}`, r2(r.ratio));
      expect(Math.abs(r.ratio - rate), `rate ${r2(r.ratio)} (${r.weapon})`).toBeLessThanOrEqual(0.08);
    });
  }
  it('a reload costs tempo and a heavy piece a little; a knife gains it (invariant of the family table)', () => {
    const at = (family: string, home: string): number => rateRatio(home, { families: [family] }, 5, 4).ratio;
    expect(at('musket', 'arquebusier')).toBeLessThan(at('crossbow', 'hunter') + 0.05);
    expect(at('crossbow', 'hunter')).toBeLessThan(0.9);
    expect(at('axe', 'barbarian')).toBeLessThan(at('knife', 'thief'));
  });

  it('spells: FIRE at G1 and ICE at G2 deal 0.8 to 1.1 of the warrior\'s swing; the newest all-enemy spell 0.25 to 0.4 a target at G3 to G8', () => {
    const got = { fire: spellShare(1, 'fire'), ice: spellShare(2, 'ice'), fir2: spellShare(3, 'fir2'), ice2: spellShare(3, 'ice2'), fir3: spellShare(4, 'fir3'),
      lit3: [spellShare(5, 'lit3'), spellShare(6, 'lit3')], ice3: spellShare(7, 'ice3'), nuke: spellShare(8, 'nuke') };
    if (REPORT) console.log('spells', JSON.stringify(got));
    for (const v of [got.fire, got.ice]) { expect(v).toBeGreaterThanOrEqual(0.8); expect(v).toBeLessThanOrEqual(1.1); }
    for (const v of [got.fir2, got.ice2, got.fir3, ...got.lit3, got.ice3, got.nuke]) { expect(v).toBeGreaterThanOrEqual(0.25); expect(v).toBeLessThanOrEqual(0.4); }
  });
});
