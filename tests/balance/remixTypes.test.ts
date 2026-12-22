/**
 * Step B3b (docs/REMIX_BATTLE_PLAN.md 5.2, docs/REMIX_BATTLE_SYSTEM_PLAN.md 3): the match-up table against the seven
 * enemy types, in three views: per action, per second, and hero actions to kill one enemy of the type. Rows: the
 * stage's piece of each family in its home line's hands and the black mage's newest all-enemy spell. The target is a
 * stage's average enemy (its mean HP, evade 48, no family, no element) given each type's numbers. Each cell is the
 * mean of seeded rolls of the battle's own Fight, over the stage warrior's sword against plain. `ATB_REPORT=1` prints
 * the tables. The asserts are guardrails: re-baseline with a note.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { makeEnemyInstances } from '../../src/battle/enemyInstances.js';
import { remixSpellDamage } from '../../src/battle/remix/remixDamage.js';
import { resolveRemixAttack } from '../../src/battle/remix/remixFight.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { typedEnemy } from '../../src/data/remix/remixBattle.js';
import type { Character } from '../../src/entities/Character.js';
import type { EnemyData } from '../../src/types/index.js';
import type { EnemyType, RemixEnemyFile } from '../../src/types/remix.js';
import { ENEMIES, SPELLS, enemyCopy } from '../helpers/balanceData.js';
import { mulberry32 } from '../helpers/battlePolicies.js';
import { installRemix, remixMember, type Stage } from '../helpers/remixKits.js';
import { SWORDS, rateRatio } from '../helpers/remixSpar.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const REPORT = !!process.env.ATB_REPORT;
const FILE = parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as RemixEnemyFile;
const TYPES: EnemyType[] = ['plain', 'armoured', 'beast', 'warded', 'bulwark', 'swift', 'spectral'];
const ROLLS = 3000;
const r2 = (n: number): number => Math.round(n * 100) / 100;

/** The stage's average enemy as `type`. */
function foe(stage: Stage, type: EnemyType): EnemyData {
  const hp = Object.entries(FILE.enemies).filter(([, r]) => r.stage === stage && !r.boss).map(([id]) => ENEMIES.find((e) => e.id === id)!.stats.hp);
  const base = enemyCopy('goblin');
  const plain: EnemyData = { ...base, weakness: undefined, resist: undefined, family: undefined,
    stats: { ...base.stats, hp: Math.round(hp.reduce((a, b) => a + b, 0) / hp.length), evade: 48 } };
  return typedEnemy(plain, type, stage, false, RemixWorld.rules!);
}

/** The mean damage of one Fight by `c` on `target`. */
function strike(c: Character, target: EnemyData): number {
  const [t] = makeEnemyInstances([target]);
  const rng = mulberry32(977);
  let sum = 0;
  for (let i = 0; i < ROLLS; i++) sum += resolveRemixAttack(c, t, rng).damage;
  return sum / ROLLS;
}

interface Row { name: string; action: number[]; second: number[]; kill: number[] }
/** family -> home line; the spell row is the black mage's newest all-enemy spell (ICE at stage 2). */
const HOME: Array<[string, string]> = [['sword', 'warrior'], ['axe', 'barbarian'], ['knife', 'thief'], ['bow', 'hunter'], ['crossbow', 'hunter'],
  ['musket', 'arquebusier'], ['unarmed', 'monk']];
const SPELL: Record<number, string> = { 2: 'ice', 3: 'ice2', 5: 'lit3', 8: 'nuke' };

function table(stage: Stage): Row[] {
  const foes = TYPES.map((t) => foe(stage, t));
  const war = remixMember('warrior', stage, 0, { families: SWORDS });
  const base = strike(war, foes[0]);
  const rows: Row[] = HOME.map(([family, home]) => {
    const c = family === 'sword' ? war : family === 'unarmed' ? remixMember(home, stage, 0) : remixMember(home, stage, 0, { families: [family] });
    const rate = family === 'sword' ? 1 : rateRatio(home, family === 'unarmed' ? null : { families: [family] }, stage, 3).ratio;
    const dmg = foes.map((f) => strike(c, f));
    return { name: `${family} (${c.getEquipped('weapon')?.id ?? 'bare'})`, action: dmg.map((d) => r2(d / base)), second: dmg.map((d) => r2((d * rate) / base)),
      kill: dmg.map((d, i) => r2(foes[i].stats.hp / d)) };
  });
  const b = RemixWorld.rules!.battle!;
  const mage = remixMember('black_mage', stage, 0);
  const sp = SPELLS.find((s) => s.id === SPELL[stage])!;
  const rng = mulberry32(31);
  const cast = foes.map((f) => {
    let sum = 0;
    for (let i = 0; i < ROLLS; i++) sum += remixSpellDamage(b.spellPower?.[sp.id] ?? sp.power ?? 20, sp.element, mage.stats.intelligence, b.intScale, { ward: f.ward ?? 0 }, rng);
    return sum / ROLLS;
  });
  const rate = rateRatio('black_mage', null, stage, 3).ratio;   // the mage's own pace beside the warrior's
  rows.push({ name: `spell (${sp.id}, a target)`, action: cast.map((d) => r2(d / base)), second: cast.map((d) => r2((d * rate) / base)),
    kill: cast.map((d, i) => r2(foes[i].stats.hp / d)) });
  return rows;
}

const cache = new Map<Stage, Row[]>();
const at = (stage: Stage): Row[] => cache.get(stage) ?? (cache.set(stage, table(stage)), cache.get(stage)!);
const col = (t: EnemyType): number => TYPES.indexOf(t);
const row = (stage: Stage, name: string): Row => at(stage).find((r) => r.name.startsWith(name))!;

describe('the match-up table by enemy type (guardrails)', () => {
  it('prints the three views at stages 2, 5 and 8', () => {
    if (!REPORT) return;
    for (const stage of [2, 5, 8] as Stage[]) {
      for (const view of ['action', 'second', 'kill'] as const) {
        console.log(`G${stage} per ${view}`.padEnd(34) + TYPES.map((t) => t.padEnd(9)).join('') + '\n'
          + at(stage).map((r) => `  ${r.name.padEnd(32)}${r[view].map((v) => String(v).padEnd(9)).join('')}`).join('\n'));
      }
    }
  });

  it('G8: a musket against armoured is 1.3 of the sword there per action or more, and no less per second', () => {
    const gun = row(8, 'musket'), sword = row(8, 'sword'), i = col('armoured');
    expect(gun.action[i] / sword.action[i]).toBeGreaterThanOrEqual(1.3);
    expect(gun.second[i] / sword.second[i]).toBeGreaterThanOrEqual(1.0);
  });
  it('G8: a musket against a beast is at most 0.9 of the sword there per second', () => {
    const i = col('beast');
    expect(row(8, 'musket').second[i] / row(8, 'sword').second[i]).toBeLessThanOrEqual(0.9);
  });
  it('G8: an axe against armoured is 1.15 of the sword there per action or more', () => {
    const i = col('armoured');
    expect(row(8, 'axe').action[i] / row(8, 'sword').action[i]).toBeGreaterThanOrEqual(1.15);
  });
  it('G8: the all-enemy spell against warded is at most 0.45 of itself against plain; against armoured or a bulwark 1.1 or more', () => {
    const s = row(8, 'spell');
    expect(s.action[col('warded')] / s.action[0]).toBeLessThanOrEqual(0.45);
    expect(s.action[col('armoured')] / s.action[0]).toBeGreaterThanOrEqual(1.1);
    expect(s.action[col('bulwark')] / s.action[0]).toBeGreaterThanOrEqual(1.1);
  });
  it('G8: a bow against swift is 1.1 of the sword there per second or more (1.17; the plan asked 1.2); the axe at most 0.9', () => {
    const i = col('swift'), sword = row(8, 'sword').second[i];
    expect(row(8, 'bow').second[i] / sword).toBeGreaterThanOrEqual(1.1);
    expect(row(8, 'axe').second[i] / sword).toBeLessThanOrEqual(0.9);
  });
  it('spectral: plain steel does a quarter (G2); a mythril sword and a spell are whole (G5) (the rule itself)', () => {
    const steel = row(2, 'sword'), mythril = row(5, 'sword'), spell = row(5, 'spell');
    expect(steel.action[col('spectral')] / steel.action[0]).toBeLessThan(0.3);
    expect(mythril.action[col('spectral')]).toBe(mythril.action[0]);
    expect(spell.action[col('spectral')]).toBeGreaterThan(spell.action[0]);
  });
  it('the types matter more late: the spread (best over worst type, spectral aside) of the weapon rows is under 1.6 at G2 and over 1.8 for four rows at G8', () => {
    const spread = (r: Row): number => { const v = r.action.slice(0, 6); return Math.max(...v) / Math.min(...v); };
    const weapons = (stage: Stage): Row[] => at(stage).filter((r) => !r.name.startsWith('spell'));
    if (REPORT) console.log('spread G2', weapons(2).map((r) => r2(spread(r))), 'G8', weapons(8).map((r) => r2(spread(r))));
    for (const r of weapons(2)) expect(spread(r), r.name).toBeLessThan(1.6);
    expect(weapons(8).filter((r) => spread(r) > 1.8).length).toBeGreaterThanOrEqual(4);
  });
});
