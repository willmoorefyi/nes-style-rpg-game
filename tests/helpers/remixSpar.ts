/**
 * Step B2: steady-state measurement for the Remix battle. A real random fight is one or two actions a hero, so the
 * opening gauge would decide a rate; a sparring foe keeps the fight going. Used by tests/balance/remixFit.test.ts (the
 * fitting report) and remixMatchups.test.ts (the guardrails).
 */
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { partyAttack } from '../../src/battle/CombatStats.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import type { RemixEnemyFile } from '../../src/types/remix.js';
import { SPELLS, enemyCopy } from './balanceData.js';
import { mulberry32 } from './battlePolicies.js';
import { runAtbBattle } from './remixAtb.js';
import { remixMember, swing, type Stage } from './remixKits.js';

const FILE = parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as RemixEnemyFile;
/** A sparring foe: the enemy's pace and evade, HP that outlasts the measurement, and a blow that fells nobody, so the
 *  rates are the steady ones (a real random fight is one or two actions a hero: the opening gauge would decide it). */
export const sparring = (id: string) => {
  const e = remixEnemy(enemyCopy(id), RemixWorld.rules);
  return { ...e, stats: { ...e.stats, hp: 9_000_000, attack: 1, hits: 1 }, ai: undefined, attackStatus: undefined };
};
export const SPAR_SECONDS = 150;
/** The plain enemies of a stage (with the stage below when it has under six). */
export const pool = (stage: number): string[] => {
  const of = (s: number): string[] => Object.entries(FILE.enemies).filter(([, r]) => r.stage === s && !r.boss).map(([id]) => id);
  return of(stage).length >= 6 ? of(stage) : [...of(stage), ...of(stage - 1)];
};
/** The warrior's weapons for the baseline: no recovery family (the "stage sword"). */
export const SWORDS = ['sword', 'rapier', 'katana', 'spear', 'polearm', 'mace'];
/** family -> [home line, per-second target against the stage sword in the warrior's hands]. */
export const HOMES: Record<string, [string, number]> = {
  musket: ['arquebusier', 0.8], pistol: ['arquebusier', 0.85], crossbow: ['hunter', 0.85], bow: ['hunter', 0.9],
  knife: ['thief', 1.0], rapier: ['fencer', 1.0], chakram: ['thief', 1.0], kusarigama: ['thief', 1.0],
  claw: ['monk', 0.97], whip: ['beastmaster', 0.97],
  axe: ['barbarian', 1.0], hammer: ['barbarian', 1.0], flail: ['witch_hunter', 1.0], great_sword: ['warrior', 1.0],
};
const FILLERS = ['hunter', 'thief', 'black_mage', 'arquebusier'];

/** The home hero's actions a second over the warrior's, with `weapon` (null: bare hands), at `stage`. */
export function rateRatio(home: string, weapon: string | null | { families: string[] }, stage: Stage, seeds = 8): { weapon: string; ratio: number; perAction: number; attack: number } {
  const make = () => [remixMember('warrior', stage, 0, { families: SWORDS }), remixMember(home, stage, 1, weapon === null ? {} : typeof weapon === 'string' ? { weapon } : weapon),
    ...FILLERS.filter((f) => f !== home).slice(0, 3).map((f, i) => remixMember(f, stage, i + 2))];
  const ids = pool(stage);
  const n = [0, 0], t = [0, 0];
  for (let s = 1; s <= seeds; s++) {
    const rng = mulberry32(s * 7919 + stage * 131);
    const r = runAtbBattle(make(), Array.from({ length: 4 }, () => sparring(ids[Math.floor(rng() * ids.length)])), SPELLS, 'careless', rng,
      { potions: 0, maxSeconds: SPAR_SECONDS });
    for (const i of [0, 1]) { n[i] += r.actions.get(`party_${i}`) ?? 0; t[i] += r.inPlay.get(`party_${i}`) ?? 0; }
  }
  const [war, hero] = make();
  return { weapon: hero.getEquipped('weapon')?.id ?? '-', ratio: (n[1] / t[1]) / (n[0] / t[0]), perAction: swing(hero) / swing(war), attack: partyAttack(hero) };
}
