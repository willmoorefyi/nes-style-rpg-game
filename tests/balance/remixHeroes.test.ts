/**
 * Step B5 (docs/REMIX_HEROES_SIDE_PLAN.md 3): the heroes' side, measured. What one enemy action does to each line of
 * parties S and R (the battle's own roll, the stage's non-boss enemies), what a random fight of four costs with no
 * heal, and what a heal gives back. `ATB_REPORT=1` prints the table. The asserts are guardrails: re-baseline with a note.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { makeEnemyInstances } from '../../src/battle/enemyInstances.js';
import { remixHealOf, remixSpellOnHero, resolveRemixEnemyAttack } from '../../src/battle/remix/remixFight.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import type { Character } from '../../src/entities/Character.js';
import type { RemixEnemyFile } from '../../src/types/remix.js';
import { SPELLS, enemyCopy } from '../helpers/balanceData.js';
import { mulberry32 } from '../helpers/battlePolicies.js';
import { runAtbBattle } from '../helpers/remixAtb.js';
import { installRemix, remixParty, type Stage } from '../helpers/remixKits.js';
import { pool } from '../helpers/remixSpar.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const REPORT = !!process.env.ATB_REPORT;
const FILE = parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as RemixEnemyFile;
const STAGES = (process.env.ATB_STAGES ? process.env.ATB_STAGES.split(',').map(Number) : [2, 5, 8]) as Stage[];
const r2 = (n: number): number => Math.round(n * 100) / 100;
const heroes = () => RemixWorld.rules!.battle!.heroes!;
const foes = (stage: Stage) => makeEnemyInstances(Object.entries(FILE.enemies).filter(([, r]) => r.stage === stage && !r.boss)
  .map(([id]) => remixEnemy(enemyCopy(id), RemixWorld.rules)));

export interface Taken { hit: number; lands: number; share: number; worst: number }
/** One enemy action on `c`, over the stage's pool: the mean landed action's damage, the land chance (of an action
 *  landing at least one hit), the expected share of full HP, and the hardest hitter's mean share. */
function taken(c: Character, stage: Stage): Taken {
  const rng = mulberry32(977);
  let dmg = 0, landed = 0, n = 0, worst = 0;
  for (const f of foes(stage)) {
    let own = 0;
    for (let i = 0; i < 150; i++) { const r = resolveRemixEnemyAttack(f, c, heroes(), rng); if (r.hit) { dmg += r.damage; own += r.damage; landed++; } n++; }
    worst = Math.max(worst, own / 150 / c.maxHp);
  }
  return { hit: dmg / Math.max(1, landed), lands: landed / n, share: dmg / n / c.maxHp, worst };
}
/** The share of its HP a party loses in a random fight of four with no heal and no potion (`careless`), and the wins. */
function fightCost(which: 'S' | 'R', stage: Stage, seeds = 60): { lost: number; win: number; seconds: number; perTurn: number } {
  let lost = 0, total = 0, wins = 0, secs = 0, turns = 0;
  const ids = pool(stage);
  for (let s = 1; s <= seeds; s++) {
    const rng = mulberry32(s * 31 + stage);
    const party = remixParty(which, stage);
    const r = runAtbBattle(party, Array.from({ length: 4 }, () => remixEnemy(enemyCopy(ids[Math.floor(rng() * ids.length)]), RemixWorld.rules)), SPELLS, 'careless', rng, { potions: 0 });
    lost += party.reduce((a, c) => a + c.maxHp - c.currentHp, 0); total += party.reduce((a, c) => a + c.maxHp, 0);
    wins += r.outcome === 'victory' ? 1 : 0; secs += r.seconds; turns += r.actions.get('party_3') ?? 0;
  }
  // perTurn: the HP the party loses between two turns of its fourth hero (party S: the white mage)
  return { lost: lost / total, win: wins / seeds, seconds: secs / seeds, perTurn: lost / Math.max(1, turns) };
}

/** Measured at step B5 by stage: [H1 warrior hit over robe hit, H3 thief share over robe share, H4 worst share on the robe, H5 party S lost, H5 party R lost]. */
const MEASURED: Record<number, [number, number, number, number, number]> = { 2: [0.57, 0.69, 0.45, 0.19, 0.16], 5: [0.67, 0.54, 0.89, 0.31, 0.21], 8: [0.79, 0.53, 0.45, 0.23, 0.13] };

describe('an enemy\'s strike on a hero (guardrails)', () => {
  for (const stage of STAGES) {
    it(`stage ${stage}: plate over robe ${MEASURED[stage]?.[0]}, thief over robe ${MEASURED[stage]?.[1]}, worst action on a robe ${MEASURED[stage]?.[2]}; a fight of four costs S ${MEASURED[stage]?.[3]} and R ${MEASURED[stage]?.[4]} of their HP`, () => {
      const s = remixParty('S', stage), r = remixParty('R', stage);
      const war = taken(s[0], stage), robe = taken(s[4], stage), thief = taken(r[3], stage);
      const cs = fightCost('S', stage), cr = fightCost('R', stage);
      const got = [r2(war.hit / robe.hit), r2(thief.share / robe.share), r2(robe.worst), r2(cs.lost), r2(cr.lost)];
      if (REPORT) {
        console.log(`G${stage} H1 ${got[0]} H3 ${got[1]} H4 ${got[2]} H5 S ${got[3]} (win ${r2(cs.win)}, ${Math.round(cs.seconds)} s) R ${got[4]} (win ${r2(cr.win)}, ${Math.round(cr.seconds)} s)`);
        for (const c of [...s, ...r.slice(1, 4)]) { const t = taken(c, stage); console.log(`   ${c.classData.id}: hp ${c.maxHp} hit ${Math.round(t.hit)} lands ${r2(t.lands)} share ${r2(t.share)} worst ${r2(t.worst)}`); }
      }
      for (const c of [...s, ...r]) expect(taken(c, stage).lands, 'the land floor (invariant)').toBeGreaterThanOrEqual(heroes().landFloor - 0.05);
      const pin = MEASURED[stage];
      if (!pin) return;
      got.forEach((g, i) => expect(Math.abs(g - pin[i]), `value ${i}: ${g}`).toBeLessThanOrEqual(i < 2 ? 0.06 : 0.05));
    });
  }
});

/** The damage spells the stage's enemies (bosses too) cast, with who casts each first. */
function enemySpells(stage: Stage): Array<{ id: string; all: boolean; caster: string }> {
  const out = new Map<string, { id: string; all: boolean; caster: string }>();
  for (const [id, row] of Object.entries(FILE.enemies)) {
    if (row.stage !== stage) continue;
    for (const sid of enemyCopy(id).spells ?? []) {
      const sp = SPELLS.find((x) => x.id === sid);
      if (sp?.effect === 'damage' && !out.has(sid)) out.set(sid, { id: sid, all: sp.targeting.startsWith('all'), caster: id });
    }
  }
  return [...out.values()];
}
const mean = (xs: number[]): number => xs.reduce((a, b) => a + b, 0) / Math.max(1, xs.length);
/** The mean share of its HP a spell takes from each hero of party S. */
function spellShare(stage: Stage, spellId: string, casterId: string): number {
  const battle = RemixWorld.rules!.battle!, spell = SPELLS.find((x) => x.id === spellId)!;
  const [caster] = makeEnemyInstances([remixEnemy(enemyCopy(casterId), RemixWorld.rules)]);
  const rng = mulberry32(31);
  return mean(remixParty('S', stage).map((c) => mean(Array.from({ length: 200 }, () => remixSpellOnHero(battle, spell, caster, c, false, rng) ?? 0)) / c.maxHp));
}
/** The newest heal of `targeting` the stage's white mage knows (not CUR4), as [id, mean amount over the mean hero's HP]. */
function healShare(stage: Stage, targeting: string): [string, number, number] {
  const party = remixParty('S', stage), wm = party[3], battle = RemixWorld.rules!.battle!;
  const known = SPELLS.filter((x) => x.effect === 'heal' && x.targeting === targeting && wm.getLearnedSpells().some((l) => l.spellId === x.id)).sort((a, b) => b.level - a.level)[0];
  if (!known) return ['-', 0, 0];
  const rng = mulberry32(7);
  const amount = mean(Array.from({ length: 300 }, () => remixHealOf(battle, known, wm.stats.intelligence, rng) ?? 0));
  return [known.id, amount / mean(party.map((c) => c.maxHp)), amount];
}

/** Measured at step B5 by stage: [H6 the mean all-party spell of the stage's casters (bosses among them), H7 single heal,
 *  H7 all-ally heal, H8 the single heal over what party S loses between two of the white mage's turns in a random fight]. */
const MAGIC: Record<number, [number, number, number, number]> = { 2: [0, 0.39, 0, 1.01], 5: [0.2, 0.49, 0.2, 0.76], 8: [0.2, 0.38, 0.21, 0.83] };

describe('enemy spells on heroes, and heals (guardrails)', () => {
  for (const stage of STAGES) {
    it(`stage ${stage}: an all-party spell takes ${MAGIC[stage]?.[0]} of a hero, the single heal gives ${MAGIC[stage]?.[1]}, the all-ally heal ${MAGIC[stage]?.[2]}; one heal is ${MAGIC[stage]?.[3]} of a turn's damage`, () => {
      const spells = enemySpells(stage).map((x) => ({ ...x, share: r2(spellShare(stage, x.id, x.caster)) }));
      const all = r2(mean(spells.filter((x) => x.all).map((x) => x.share)));
      const [one, oneShare, amount] = healShare(stage, 'single_ally'), [many, manyShare] = healShare(stage, 'all_allies');
      const got = [all || 0, r2(oneShare), r2(manyShare), r2(amount / fightCost('S', stage).perTurn)];
      if (REPORT) console.log(`G${stage} H6 all ${got[0]} [${spells.map((x) => `${x.id}${x.all ? '*' : ''} ${x.share}`).join(', ')}] H7 ${one} ${got[1]} ${many} ${got[2]} H8 ${got[3]}`);
      const pin = MAGIC[stage];
      if (!pin) return;
      got.forEach((g, i) => expect(Math.abs(g - pin[i]), `value ${i}: ${g}`).toBeLessThanOrEqual(i === 3 ? 0.15 : 0.05));
    });
  }
});

/** Abilities step A2 (docs/REMIX_ABILITIES_PLAN.md 4, 14), arithmetic on party S: casts of the strongest spell a full
 *  pool pays for. [H9 the black mage's strongest damage spell (6 to 12), H10 the white mage's strongest single heal (5 to 10)]. */
const CASTS: Record<number, [number, number]> = { 2: [10, 21], 5: [6, 8], 8: [6, 15] };
/** Stages whose H10 sits off the band, pinned as measured (logged in the plan's section 14). */
const H10_OFF: number[] = [2, 8];   // CURE costs 2 at stage 2 (21 casts); at stage 8 the kit's strongest single heal is still CUR3 (15)

describe('a full pool in casts (step A2 guardrails)', () => {
  const casts = (c: Character, pick: (id: string) => boolean): [string, number] => {
    const best = SPELLS.filter((x) => pick(x.id) && c.getLearnedSpells().some((l) => l.spellId === x.id)).sort((a, b) => b.level - a.level)[0];
    return best ? [best.id, c.getSpellCharges(best.level)] : ['-', 0];
  };
  for (const stage of STAGES) {
    it(`stage ${stage}: the black mage casts its strongest damage spell ${CASTS[stage]?.[0]} times (6 to 12), the white mage its strongest single heal ${CASTS[stage]?.[1]} times (5 to 10)`, () => {
      const party = remixParty('S', stage);
      const [nuke, n] = casts(party[4], (id) => SPELLS.find((x) => x.id === id)!.effect === 'damage');
      const [heal, h] = casts(party[3], (id) => { const x = SPELLS.find((y) => y.id === id)!; return x.effect === 'heal' && x.targeting === 'single_ally'; });
      if (REPORT) console.log(`G${stage} H9 ${nuke} ${n} of ${party[4].maxMp} MP, H10 ${heal} ${h} of ${party[3].maxMp} MP`);
      const pin = CASTS[stage];
      if (!pin) return;
      expect([n, h]).toEqual(pin);
      expect(n).toBeGreaterThanOrEqual(6);
      expect(n).toBeLessThanOrEqual(12);
      if (!H10_OFF.includes(stage)) { expect(h).toBeGreaterThanOrEqual(5); expect(h).toBeLessThanOrEqual(10); }
    });
  }
});
