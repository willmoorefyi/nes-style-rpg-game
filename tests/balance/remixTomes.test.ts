/**
 * The tomes against the cloak a mage gives up for one (docs/REMIX_GEAR_PLAN.md 15, "Measured"; the band is AB1 of
 * docs/REMIX_ABILITIES_PLAN.md: 1.05 to 1.35 times). Party S's two mages wear the kit's cloak, then the tome, on the
 * same seeds. Guardrails: each number is pinned near its measured value (in the name); re-baseline with a note.
 * `ATB_REPORT=1` prints the measurements.
 */
import { readFileSync } from 'node:fs';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import type { EnemyData } from '../../src/types/index.js';
import type { RemixEnemyFile } from '../../src/types/remix.js';
import { SPELLS, enemyCopy } from '../helpers/balanceData.js';
import { mulberry32 } from '../helpers/battlePolicies.js';
import { runAtbBattle } from '../helpers/remixAtb.js';
import { REFERENCE_FIGHTS } from '../helpers/remixFights.js';
import { installRemix, remixParty, type Stage } from '../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const SEEDS = 200;
const WHITE = 'party_3', BLACK = 'party_4';   // party S's mages (PARTY_S)
const ENEMY_FILE = parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as RemixEnemyFile;
type Foes = (rng: () => number) => EnemyData[];

/** Four random enemies of the stage's field. */
const field = (stage: Stage): Foes => (rng) => {
  const pool = Object.entries(ENEMY_FILE.enemies).filter(([, r]) => r.stage === stage && !r.boss).map(([id]) => id);
  return [0, 1, 2, 3].map(() => remixEnemy(enemyCopy(pool[Math.floor(rng() * pool.length)]), RemixWorld.rules));
};
const boss = (id: string): Foes => () => REFERENCE_FIGHTS.find((x) => x.enemies[0] === id)!.enemies.map((e) => remixEnemy(enemyCopy(e), RemixWorld.rules));

interface Arm { win: number; dps: number; taken: number }
/** Party S at `stage`, both mages with `tome` in the off hand (null: the kit's cloak): the win rate (%), the black
 *  mage's damage per second in play, and the damage the two mages take a battle. */
function arm(stage: Stage, tome: string | null, foes: Foes, potions: number): Arm {
  let wins = 0, dealt = 0, seconds = 0, taken = 0;
  for (let s = 1; s <= SEEDS; s++) {
    const rng = mulberry32(s * 7919 + stage * 131);
    const party = remixParty('S', stage);
    for (const i of [3, 4]) {
      expect(party[i].getEquipped('shield')?.line, 'the kit wears a cloak').toBe('cloak');
      if (tome) expect(party[i].equip('shield', ItemRegistry.getItem(tome)!)).not.toBe(false);
    }
    const r = runAtbBattle(party, foes(rng), SPELLS, 'skilled', rng, { potions, onAction: (a) => {
      for (const e of a.damageEvents) {
        if (e.isHeal) continue;
        if (!a.isEnemy && a.actorId === BLACK && !e.targetId.startsWith('party')) dealt += e.damage;
        if (a.isEnemy && (e.targetId === WHITE || e.targetId === BLACK)) taken += e.damage;
      }
    } });
    seconds += r.inPlay.get(BLACK) ?? 0;
    if (r.outcome === 'victory') wins++;
  }
  return { win: (100 * wins) / SEEDS, dps: dealt / seconds, taken: taken / SEEDS };
}

/** [tome, fight, stage, enemies, potions, the black mage's damage factor, the win rate with the cloak, with the tome, the mages' damage taken factor]. */
const CASES: Array<[string, string, Stage, Foes, number, number, number, number, number]> = [
  ['primer', 'the stage 2 field', 2, field(2), 0, 1.08, 92.5, 94.5, 1.04],
  ['primer', 'Astos', 3, boss('astos'), 5, 1.11, 84.5, 83.5, 1.02],
  ['grimoire', 'the stage 5 field', 5, field(5), 0, 1.16, 100, 100, 1.17],
  ['grimoire', 'the Ashen Queen', 5, boss('ashen_queen'), 5, 1.16, 84, 86, 1.08],
  ['lufenian_codex', 'the stage 8 field', 8, field(8), 0, 1.22, 100, 100, 1.05],
  ['lufenian_codex', 'the Tusk King', 8, boss('tusk_king'), 5, 1.22, 90, 85.5, 1.07],
];

describe('a tome is a choice against the cloak: more spell damage, more damage taken (gear plan 15)', () => {
  for (const [tome, name, stage, foes, potions, factor, cloakWin, tomeWin, hurt] of CASES) {
    it(`${tome}, ${name}: the black mage deals x${factor} (band 1.05 to 1.35), the party wins ${cloakWin} % with cloaks and ${tomeWin} % with tomes (within 8 points: neither always nor never the pick), the mages take x${hurt}`, () => {
      const a = arm(stage, null, foes, potions), b = arm(stage, tome, foes, potions);
      const got = b.dps / a.dps, took = b.taken / a.taken;
      if (process.env.ATB_REPORT) console.log('tome', tome, name, got.toFixed(2), a.win, b.win, took.toFixed(2));
      expect(Math.abs(got - factor)).toBeLessThanOrEqual(0.04);
      expect(Math.abs(a.win - cloakWin)).toBeLessThanOrEqual(4);
      expect(Math.abs(b.win - tomeWin)).toBeLessThanOrEqual(4);
      expect(Math.abs(took - hurt)).toBeLessThanOrEqual(0.08);
      expect(factor).toBeGreaterThanOrEqual(1.05);
      expect(factor).toBeLessThanOrEqual(1.35);
      expect(Math.abs(tomeWin - cloakWin)).toBeLessThanOrEqual(8);
    }, 120_000);
  }
});
