/**
 * The Classic replay hash (REMIX_ATB_CORE_PLAN 4.4): the message log of 200 seeded Classic battles on the real state
 * machine, hashed. The Remix battle work must not change a Classic battle; this fails if it does.
 *
 * Re-record the hash only in a change that means to alter Classic battles, and say why beside it.
 * Recorded 2026-12-21, after the FAST / SLOW fix (the original's hit multiplier).
 */
import { describe, expect, it } from 'vitest';
import { createHash } from 'node:crypto';
import { mulberry32, runBattle, type Policy } from '../helpers/battlePolicies.js';
import { SPELLS, enemyCopy, makeParty, rollFormation, type Zone } from '../helpers/balanceData.js';
import type { EnemyData } from '../../src/types/index.js';

interface Fight { name: string; level: number; kit: string; policy: Policy; potions: number;
  enemies: (rng: () => number) => EnemyData[] }
const ids = (...list: string[]) => (): EnemyData[] => list.map(enemyCopy);
const zone = (z: Zone) => (rng: () => number): EnemyData[] => rollFormation(z, rng);

const FIGHTS: Fight[] = [
  { name: 'garland', level: 3, kit: 'full', policy: 'sensible', potions: 3, enemies: ids('garland') },
  { name: 'temple formation', level: 2, kit: 'start', policy: 'sensible', potions: 2, enemies: zone('temple') },
  { name: 'east formation', level: 3, kit: 'start', policy: 'careless', potions: 0, enemies: zone('east') },
  { name: 'nine pirates', level: 4, kit: 'full', policy: 'sensible', potions: 3, enemies: ids(...Array<string>(9).fill('pirate')) },
  { name: 'astos', level: 11, kit: 'w_elfheim', policy: 'sensible', potions: 3, enemies: ids('astos') },
  { name: 'vampire', level: 14, kit: 'w_melmond', policy: 'sensible', potions: 3, enemies: ids('vampire') },
  { name: 'lich', level: 17, kit: 'w_s12', policy: 'sensible', potions: 3, enemies: ids('lich') },
  { name: 'ogres and a gigas', level: 20, kit: 'w_crescent', policy: 'careless', potions: 0, enemies: ids('ogre', 'ogre', 'hill_gigas') },
];
const SEEDS = 25;
const RECORDED = '0ab97aba23839728fdeead30ff4de324a84be799';

describe('Classic replay', () => {
  it(`${FIGHTS.length * SEEDS} seeded Classic battles replay line for line (invariant)`, () => {
    const hash = createHash('sha1');
    let battles = 0, lines = 0;
    for (const [f, fight] of FIGHTS.entries()) {
      for (let s = 0; s < SEEDS; s++) {
        const rng = mulberry32(1000 * (f + 1) + s);
        const party = makeParty(fight.level, fight.kit, fight.policy !== 'careless');
        const run = runBattle(party, fight.enemies(rng), SPELLS, fight.policy, rng, { potions: { n: fight.potions } });
        hash.update(`${fight.name}#${s}:${run.outcome}:${run.rounds}\n${run.log.join('\n')}\n`);
        battles++; lines += run.log.length;
      }
    }
    expect(battles).toBe(200);
    expect(lines).toBe(3563);
    expect(hash.digest('hex')).toBe(RECORDED);
  });
});
