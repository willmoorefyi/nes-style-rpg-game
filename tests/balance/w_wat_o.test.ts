/**
 * Classic playtest fix (CS-L343): the Waterfall cave's wardens, the fixed fight on the one-cell passage up to the
 * automaton's vault (waterfall-cave (4, 8), flag WATERFALL_GUARD_DEFEATED, no Run: isBoss), against the upgraded party
 * (`UPGRADED_PARTY`) with the stage kit `w_s21` and 3 potions, on the real `BattleStateMachine` (400 seeds, the
 * `fighter` policy). S21's band is [25, 29] (its curve level about L29).
 *
 * The original's regular monsters fall to this party without a scratch (every formation of the region's roster measured 100 %
 * won with nobody down), so "a real challenge" is measured by what it costs: the share of runs in which a hero falls
 * and the party's HP left. Three dragon zombies and two king mummies: the party nearly always wins, but loses a hero
 * in about 2 runs of 3 at the band's middle (L27), and below the band it can lose. Each bound sits at least 3 points from its measured value (in the name).
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { enemyCopy, makeParty, SPELLS, UPGRADED_PARTY } from '../helpers/balanceData.js';
import { mulberry32, runBattle } from '../helpers/battlePolicies.js';
import type { MapData } from '../../src/types/index.js';

const N = 400;
const MAP = parse(readFileSync('assets/maps/ai/waterfall-cave.yaml', 'utf-8')) as MapData;
const FIGHT = MAP.scriptedEncounters!.find((e) => e.flag === 'WATERFALL_GUARD_DEFEATED')!;

/** [win, a hero fell, HP left] as shares (0-1) over N seeded runs at `level`. */
function measure(level: number): [number, number, number] {
  let win = 0, fell = 0, hp = 0;
  for (let s = 1; s <= N; s++) {
    const party = makeParty(level, 'w_s21', true, UPGRADED_PARTY);
    const max = party.reduce((a, c) => a + c.maxHp, 0);
    const r = runBattle(party, FIGHT.enemyIds.map(enemyCopy), SPELLS, 'fighter', mulberry32(s * 7919 + level * 131 + 343),
      { potions: { n: 3 } });
    if (r.outcome === 'victory') win++;
    if (party.some((c) => c.currentHp <= 0)) fell++;
    hp += party.reduce((a, c) => a + Math.max(0, c.currentHp), 0) / max;
  }
  return [win / N, fell / N, hp / N];
}

describe('w_wat_o: the Waterfall wardens (S21, kit w_s21)', () => {
  it('the fight: three dragon zombies and two king mummies, a boss fight (no Run), on the one-cell passage (invariant)', () => {
    expect(FIGHT.enemyIds).toEqual(['dragon_zombie', 'dragon_zombie', 'dragon_zombie', 'king_mummy', 'king_mummy']);
    expect([FIGHT.x, FIGHT.y, FIGHT.isBoss, FIGHT.npc]).toEqual([4, 8, true, undefined]);
  });

  const L27 = measure(27);
  it('fighter Lv27: wins >= 92 % (95.75), a hero falls in 55-75 % (65.0), HP left <= 65 % (59.4)', () => {
    expect(L27[0]).toBeGreaterThanOrEqual(0.92);
    expect(L27[1]).toBeGreaterThanOrEqual(0.55);
    expect(L27[1]).toBeLessThanOrEqual(0.75);
    expect(L27[2]).toBeLessThanOrEqual(0.65);
  });

  it('fighter Lv25, below the band: wins at most 92 % (88.5); Lv32 above it: a hero falls in at most 50 % (43.5)', () => {
    expect(measure(25)[0]).toBeLessThanOrEqual(0.92);
    expect(measure(32)[1]).toBeLessThanOrEqual(0.5);
  });
});
