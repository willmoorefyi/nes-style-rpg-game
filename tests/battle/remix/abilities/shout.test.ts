/**
 * Abilities step A4a (docs/REMIX_ABILITIES_PLAN.md 6.3): Shout. Every living ally's hit % +20 and its strikes x1.3 for three of
 * its own turns; each enemy is shaken 35 % of the time and then rolls fear as the FEAR spell does; it costs the turn; cooldown five own turns. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixBattleMachine } from '../../../../src/battle/remix/RemixBattleMachine.js';
import { resolveRemixAttack } from '../../../../src/battle/remix/remixFight.js';
import type { StagedAction } from '../../../../src/battle/remix/remixTurn.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../../src/data/remix/remixBattle.js';
import type { EnemyData } from '../../../../src/types/index.js';
import { SPELLS, enemyCopy } from '../../../helpers/balanceData.js';
import { mulberry32 } from '../../../helpers/battlePolicies.js';
import { atbRules } from '../../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const BRB = 'party_1';
const tame = (id: string, more: Partial<EnemyData> = {}): EnemyData => {
  const e = remixEnemy(enemyCopy(id), RemixWorld.rules);
  return { ...e, stats: { ...e.stats, hp: 99999 }, attackScale: 0.01, spellScale: 0.01, ...more };
};
function battle(foes: EnemyData[], seed = 5): RemixBattleMachine {
  const m = new RemixBattleMachine({ party: remixParty('S', 3), enemies: foes, spells: SPELLS, canRun: false }, atbRules(), mulberry32(seed), RemixWorld.rules!.battle);
  m.startBattle(); m.begin();
  return m;
}
/** Everyone defends; the barbarian shouts when `shout` and ready. Returns the next action of `who`. */
function turnOf(m: RemixBattleMachine, who: string, shout = false): StagedAction {
  for (;;) {
    for (const id of [...m.ready]) m.submit(id === BRB && shout ? { type: 'ability', actorId: BRB, abilityId: 'shout' } : { type: 'defend', actorId: id });
    const a = m.update(m.untilNext());
    if (a && a.actorId === who) return a;
    if (m.isOver || m.clock.time > 3000) throw new Error(`no turn of ${who}`);
  }
}

describe('Shout', () => {
  it('the record: barbarian and berserker, hit +20 and strikes x1.3 for 3 own turns, 35 % of enemies roll FEAR, cooldown 5', () => {
    expect(RemixWorld.rules!.battle!.abilities!.find((a) => a.id === 'shout')).toMatchObject(
      { classes: ['barbarian', 'berserker'], effect: 'shout', target: 'allies', hit: 20, power: 1.3, turns: 3, fear: 0.35, cooldown: 5 });
  });

  it('every living ally gets +20 hit and x1.3 on its strikes; a fallen one gets none; the action costs the turn and plays as an effect on all', () => {
    const m = battle([tame('ogre'), tame('ogre')]);
    m.allParty[4].currentHp = 0;
    const a = turnOf(m, BRB, true);
    expect(a.kind).toBe('all');
    expect(a.abilityName).toBe('Shout');
    expect(a.messages[0].text).toBe(`${m.allParty[1].name} shouts!`);
    expect(a.damageEvents).toEqual([]);
    expect([0, 1, 2, 3].map((i) => m.abilities.aimOf(`party_${i}`))).toEqual([20, 20, 20, 20]);
    expect(m.abilities.aimOf('party_4')).toBe(0);
    expect(m.abilities.strike('party_0', 'enemy_0')).toEqual({ armour: 1, hit: 20, damage: 1.3 });
  });

  it('the aim lasts three of each ally\'s own turns and is gone on the fourth', () => {
    const m = battle([tame('ogre'), tame('ogre')]);
    turnOf(m, BRB, true);
    for (const turn of [1, 2, 3]) {
      turnOf(m, 'party_0');
      expect(m.abilities.aimOf('party_0'), `turn ${turn}`).toBe(20);
    }
    turnOf(m, 'party_0');
    expect(m.abilities.aimOf('party_0')).toBe(0);
  });

  it('a shouted Fight deals 1.3 times what the same roll deals without (the floor of it)', () => {
    const fight = (shouted: boolean): number => {
      const m = battle([tame('ogre'), tame('ogre')], 12);
      if (shouted) m.abilities.raiseAim('party_0', 0, 1.3, 3);
      for (;;) {
        for (const id of [...m.ready]) m.submit(id === 'party_0' ? { type: 'fight', actorId: id, targetId: 'enemy_0' } : { type: 'defend', actorId: id });
        const a = m.update(m.untilNext());
        if (a && a.actorId === 'party_0') return a.damageEvents[0]?.damage ?? 0;
      }
    };
    expect(fight(false)).toBeGreaterThan(0);
    expect(fight(true)).toBe(Math.floor(fight(false) * 1.3));
  });

  it('+20 hit lands more often on a foe that is hard to hit', () => {
    const m = battle([tame('ogre', { stats: { ...tame('ogre').stats, evade: 150 } })]);
    const [war] = m.allParty, foe = m.livingEnemies[0];
    const share = (hit: number): number => {
      const rng = mulberry32(31);
      let n = 0;
      for (let i = 0; i < 2000; i++) if (resolveRemixAttack(war, foe, rng, { armour: 1, hit }).hit) n++;
      return n / 2000;
    };
    expect(share(20)).toBeGreaterThan(share(0) + 0.03);
  });

  it('35 % of enemies roll fear as FEAR does: about three in ten are frightened, a status-protected foe never is', () => {
    let frightened = 0, rolls = 0;
    for (let seed = 1; seed <= 30; seed++) {
      const m = battle([tame('ogre'), tame('ogre'), tame('ogre')], seed);
      const a = turnOf(m, BRB, true);
      frightened += m.livingEnemies.filter((e) => e.status.has('fear')).length;
      rolls += 3;
      expect(a.messages.filter((x) => / is frightened!$| is unaffected\.$/.test(x.text))).toHaveLength(3);
    }
    expect(frightened).toBeGreaterThan(rolls * 0.15);
    expect(frightened).toBeLessThan(rolls * 0.5);
    for (let seed = 1; seed <= 10; seed++) {
      const m = battle([tame('ogre', { protect: ['status'] }), tame('ogre', { protect: ['status'] })], seed);
      turnOf(m, BRB, true);
      expect(m.livingEnemies.some((e) => e.status.has('fear'))).toBe(false);
    }
  });

  it('the cooldown is five own turns', () => {
    const m = battle([tame('ogre'), tame('ogre')]);
    turnOf(m, BRB, true);
    for (const left of [5, 4, 3, 2, 1]) {
      while (!m.ready.includes(BRB)) { for (const id of [...m.ready]) m.submit({ type: 'defend', actorId: id }); m.update(m.untilNext()); }
      expect(m.abilities.turnsLeft(BRB, 'shout')).toBe(left);
      expect(m.submit({ type: 'ability', actorId: BRB, abilityId: 'shout' })).toBe(false);
      turnOf(m, BRB);
    }
    while (!m.ready.includes(BRB)) { for (const id of [...m.ready]) m.submit({ type: 'defend', actorId: id }); m.update(m.untilNext()); }
    expect(m.submit({ type: 'ability', actorId: BRB, abilityId: 'shout' })).toBe(true);
  });
});
