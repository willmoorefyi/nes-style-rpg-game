/**
 * The turn-based Remix reference (docs/REMIX_ATB_CORE_PLAN.md 4.5), recorded 2026-12-21 before the ATB battle: eight
 * boss fights with the reference parties S and R of their gear stage (tests/helpers/remixKits.ts), Remix enemies
 * (HP x1.5, damage x1.15), the sensible policy, five potions, 300 seeds. The ATB battle (B1a) and the new formulas (B2)
 * are judged against these numbers. Guardrails: each win rate is pinned within 3 points of its measured value (in the
 * name); re-baseline with a note when a pass means to move it.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { installRemix, remixParty, type Stage } from '../helpers/remixKits.js';
import { mulberry32, runBattle } from '../helpers/battlePolicies.js';
import { SPELLS, enemyCopy } from '../helpers/balanceData.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';

export interface ReferenceFight { name: string; stage: Stage; enemies: string[]; win: { S: number; R: number }; rounds: { S: number; R: number } }
/** The fights, with the measured turn-based win rate (%) and median rounds of a win. */
export const REFERENCE_FIGHTS: ReferenceFight[] = [
  { name: 'Garland', stage: 1, enemies: ['garland'], win: { S: 100, R: 100 }, rounds: { S: 5, R: 6 } },
  { name: 'nine pirates', stage: 2, enemies: Array<string>(9).fill('pirate'), win: { S: 100, R: 100 }, rounds: { S: 2, R: 2 } },
  { name: 'Astos and three gargoyles', stage: 3, enemies: ['astos', 'gargoyle', 'gargoyle', 'gargoyle'], win: { S: 99.7, R: 92.7 }, rounds: { S: 3, R: 5 } },
  { name: 'the Vampire and three mummies', stage: 4, enemies: ['vampire', 'mummy', 'mummy', 'mummy'], win: { S: 99, R: 100 }, rounds: { S: 2, R: 3 } },
  { name: 'Lich and two earth elementals', stage: 4, enemies: ['lich', 'earth_elemental', 'earth_elemental'], win: { S: 86.3, R: 57 }, rounds: { S: 4, R: 6 } },
  { name: 'the Ashen Queen and a fire lizard', stage: 5, enemies: ['ashen_queen', 'fire_lizard'], win: { S: 96.7, R: 83 }, rounds: { S: 3, R: 5 } },
  { name: 'the Tusk King and two sabertooths', stage: 8, enemies: ['tusk_king', 'sabertooth', 'sabertooth'], win: { S: 100, R: 100 }, rounds: { S: 5, R: 6 } },
  { name: 'Lord Nocturne and two bloodbones', stage: 8, enemies: ['lord_nocturne', 'bloodbones', 'bloodbones'], win: { S: 100, R: 100 }, rounds: { S: 5, R: 6 } },
];
const SEEDS = 300;

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

function measure(f: ReferenceFight, which: 'S' | 'R'): { win: number; rounds: number } {
  let wins = 0;
  const rounds: number[] = [];
  for (let s = 1; s <= SEEDS; s++) {
    const rng = mulberry32(s * 7919 + f.stage * 131);
    const foes = f.enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules));
    const r = runBattle(remixParty(which, f.stage), foes, SPELLS, 'sensible', rng, { potions: { n: 5 } });
    if (r.outcome === 'victory') { wins++; rounds.push(r.rounds); }
  }
  rounds.sort((a, b) => a - b);
  return { win: Math.round((1000 * wins) / SEEDS) / 10, rounds: rounds[Math.floor(rounds.length / 2)] ?? 0 };
}

describe('the turn-based Remix reference (guardrails)', () => {
  for (const f of REFERENCE_FIGHTS) for (const which of ['S', 'R'] as const) {
    it(`${f.name}, G${f.stage}, party ${which}: win ${f.win[which]} %, ${f.rounds[which]} rounds`, () => {
      const m = measure(f, which);
      expect(Math.abs(m.win - f.win[which]), `win ${m.win}`).toBeLessThanOrEqual(3);
      expect(Math.abs(m.rounds - f.rounds[which]), `rounds ${m.rounds}`).toBeLessThanOrEqual(2);
    });
  }
});
