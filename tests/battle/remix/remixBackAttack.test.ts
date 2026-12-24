/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16), step 1: in a Back Attack the heroes' rows
 * are reversed, through the real machine. A hero whose set row is the rear deals, takes and is targeted as the front;
 * a front-set hero as the rear. Real data; the random source is a constant, so two battles that differ only in the
 * formation or in a hero's set row roll the same strike and the damage differs by the rows' factor alone.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import type { Formation } from '../../../src/battle/remix/remixRows.js';
import type { StagedAction } from '../../../src/battle/remix/remixTurn.js';
import type { BattleCommand } from '../../../src/battle/BattleCommands.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import type { Row } from '../../../src/types/remix.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { atbRules } from '../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const rules = () => RemixWorld.rules!.battle!.rows!;
/** Party R at stage 4: 0 warrior (melee), 1 arquebusier (gun), 2 hunter (bow), 3 thief (melee), 4 black mage (knife, spells). */
const WAR = 0, HNT = 2, THF = 3, BLM = 4;
/** Every strike lands, none is a critical, and every roll is the same one. */
const FIXED = 0.3;
const STEPS = 20000;

interface Opts { formation?: Formation; rows?: Partial<Record<number, Row>>; rng?: () => number; only?: number }
/** A battle against tough copies (fifty times the HP: nothing falls); `rows`: the set row by party slot; `only`: every
 *  other hero is down, so an enemy can strike that one alone. */
function battle(enemies: string[], o: Opts = {}) {
  const party = remixParty('R', 4);
  for (const [i, row] of Object.entries(o.rows ?? {})) party[Number(i)].row = row;
  const m = new RemixBattleMachine({ party, enemies: enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)).map((e) => ({ ...e, stats: { ...e.stats, hp: e.stats.hp * 50 } })),
    spells: SPELLS, canRun: false, formation: o.formation }, atbRules(), o.rng ?? (() => FIXED));
  m.startBattle();
  m.begin();
  if (o.only !== undefined) party.forEach((c, i) => { if (i !== o.only) c.currentHp = 0; });
  return { m, party };
}
type Setup = ReturnType<typeof battle>;

/** Runs the battle until `want` is staged; the heroes stay up (those standing), every hero but `acts` waits. */
function play({ m, party }: Setup, want: (a: StagedAction) => boolean, acts?: { slot: number; cmd: Omit<BattleCommand, 'actorId'> }): StagedAction {
  for (let i = 0; i < STEPS && !m.isOver; i++) {
    for (const id of [...m.ready]) {
      if (acts && id === `party_${acts.slot}`) m.submit({ ...acts.cmd, actorId: id } as BattleCommand); else m.defer(id);
    }
    for (const c of party) if (c.currentHp > 0) c.currentHp = c.maxHp;
    const a = m.update(Math.max(m.untilNext(), 0.01));
    if (a && want(a)) return a;
  }
  throw new Error('the action never took the stage');
}
const dealt = (a: StagedAction): number => a.damageEvents.filter((e) => !e.isHeal).reduce((s, e) => s + e.damage, 0);
/** The damage of hero `slot`'s first Fight (or spell) on enemy `target`. */
function strike(enemies: string[], slot: number, o: Opts, target = 0, spellId?: string): number {
  const s = battle(enemies, o);
  const cmd = spellId ? { type: 'magic' as const, spellId, targetId: `enemy_${target}` } : { type: 'fight' as const, targetId: `enemy_${target}` };
  const a = play(s, (x) => x.actorId === `party_${slot}` && x.command?.type === cmd.type, { slot, cmd });
  expect(a.missed, 'the fixed roll lands').toBe(false);
  return dealt(a);
}
/** The damage of the enemy's first Fight that lands on hero `slot` (the only one standing). */
function taken(slot: number, o: Opts): number {
  const a = play(battle(['ogre'], { ...o, only: slot }), (x) => x.isEnemy && x.command?.type === 'fight' && x.command.targetId === `party_${slot}` && !x.missed);
  return dealt(a);
}
const scaled = (damage: number, factor: number): number => Math.max(1, Math.floor(damage * factor));

describe('a Back Attack through the machine: the rows are reversed', () => {
  it('the rows a hero fights from are the other ones', () => {
    const { m } = battle(['ogre'], { formation: 'back' });
    expect([WAR, 1, HNT, THF, BLM].map((i) => m.rows.chosen(`party_${i}`))).toEqual(['front', 'rear', 'rear', 'front', 'rear']);
    expect([WAR, 1, HNT, THF, BLM].map((i) => m.rows.hero(`party_${i}`))).toEqual(['rear', 'front', 'front', 'rear', 'front']);
  });

  it('damage dealt: a front-set melee hero strikes at the rear factor', () => {
    const full = strike(['ogre'], WAR, {});
    expect(full).toBeGreaterThan(4);
    expect(strike(['ogre'], WAR, { formation: 'back' })).toBe(scaled(full, rules().rear));
    expect(strike(['ogre'], WAR, { rows: { [WAR]: 'rear' } }), 'the same strike from the rear of a normal battle').toBe(scaled(full, rules().rear));
    const thief = strike(['ogre'], THF, {});
    expect(strike(['ogre'], THF, { formation: 'back' })).toBe(scaled(thief, rules().rear));
  });

  it('damage dealt: a rear-set melee hero strikes at the front factor', () => {
    const front = strike(['ogre'], BLM, { rows: { [BLM]: 'front' } });   // the knife from the front of a normal battle
    expect(front).toBeGreaterThan(2);
    expect(strike(['ogre'], BLM, {}), 'a normal battle: the mage is in the rear').toBe(scaled(front, rules().rear));
    expect(strike(['ogre'], BLM, { formation: 'back' })).toBe(front);
    expect(strike(['ogre'], WAR, { formation: 'back', rows: { [WAR]: 'rear' } }), 'a warrior set to the rear').toBe(strike(['ogre'], WAR, {}));
  });

  it('damage dealt: a ranged strike and a spell are unchanged, whatever the row', () => {
    const bow = strike(['ogre'], HNT, {});
    expect(bow).toBeGreaterThan(1);
    expect(strike(['ogre'], HNT, { formation: 'back' })).toBe(bow);
    expect(strike(['ogre'], HNT, { formation: 'back', rows: { [HNT]: 'front' } })).toBe(bow);
    const fire = strike(['ogre'], BLM, {}, 0, 'fire');
    expect(fire).toBeGreaterThan(1);
    expect(strike(['ogre'], BLM, { formation: 'back' }, 0, 'fire')).toBe(fire);
    expect(strike(['ogre'], BLM, { formation: 'back', rows: { [BLM]: 'front' } }, 0, 'fire')).toBe(fire);
  });

  it('melee reach on a rear enemy: the front-set hero meets the stacking floor, the rear-set hero the one half', () => {
    const foes = ['ogre', 'ogre_mage'];   // the mage is called to the rear and is covered while the ogre stands
    const full = strike(foes, WAR, { rows: { [WAR]: 'rear' }, formation: 'back' }, 0);   // fights from the front, on the front
    expect(rules().floor).toBe(rules().rear * rules().rear);
    const onRear = strike(foes, WAR, { rows: { [WAR]: 'rear' }, formation: 'back' }, 1);   // front on rear
    const bothRear = strike(foes, WAR, { formation: 'back' }, 1);                          // rear on rear: the floor
    const base = strike(foes, WAR, {}, 1);                                                 // a normal battle: front on rear
    expect(onRear).toBe(base);
    expect(bothRear).toBeLessThan(onRear);
    // the same roll on the mage, at one half and at the floor (a quarter)
    const raw = strike(foes, WAR, { rows: { [WAR]: 'rear' }, formation: 'surrounded' }, 1);   // no rows on the heroes' side: x0.5 (the mage's cover)
    expect(onRear).toBe(raw);
    expect(bothRear).toBeGreaterThanOrEqual(Math.floor(raw / 2));
    expect(bothRear).toBeLessThanOrEqual(Math.ceil(raw / 2));
    expect(full).toBeGreaterThan(0);
    // a bow reaches the rear at full
    expect(strike(foes, HNT, { formation: 'back' }, 1)).toBe(strike(foes, HNT, {}, 1));
  });

  it('Surrounded (the user\'s note of 2026-12-24): every hero counts as the front, whatever its set row', () => {
    const mageFront = taken(BLM, { rows: { [BLM]: 'front' } });
    expect(taken(BLM, {}), 'a normal battle: the mage is covered').toBeLessThan(mageFront);
    expect(taken(BLM, { formation: 'surrounded' }), 'set to the rear, struck in full').toBe(mageFront);
    expect(taken(WAR, { formation: 'surrounded', rows: { [WAR]: 'rear' } })).toBe(taken(WAR, {}));
    const { m, party } = battle(['ogre'], { formation: 'surrounded' });
    const ids = party.map((_, i) => `party_${i}`);
    expect(ids.map((id) => m.rows.hero(id))).toEqual(ids.map(() => 'front'));
    expect(m.rows.weights(ids)).toEqual(ids.map(() => rules().frontWeight));
    // the knife of a rear-set mage strikes at the front factor too
    expect(strike(['ogre'], BLM, { formation: 'surrounded' })).toBe(strike(['ogre'], BLM, { rows: { [BLM]: 'front' } }));
  });

  it('damage taken: a front-set hero takes the rear\'s share, a rear-set hero the full strike', () => {
    const full = taken(WAR, {});
    expect(full).toBeGreaterThan(4);
    expect(taken(WAR, { formation: 'back' })).toBe(scaled(full, rules().rearTaken ?? rules().rear));
    expect(taken(WAR, { formation: 'back', rows: { [WAR]: 'rear' } })).toBe(full);
    const mageFront = taken(BLM, { rows: { [BLM]: 'front' } });
    expect(taken(BLM, {}), 'a normal battle: the mage is covered').toBe(scaled(mageFront, rules().rearTaken ?? rules().rear));
    expect(taken(BLM, { formation: 'back' })).toBe(mageFront);
  });

  it('targeting: the enemies pick rear-set heroes about twice as often as front-set ones', () => {
    const hit = [0, 0, 0, 0, 0];
    for (let seed = 1; seed <= 30; seed++) {
      const { m, party } = battle(['ogre', 'ogre'], { formation: 'back', rng: mulberry32(seed) });
      expect(m.rows.weights(['party_0', 'party_1', 'party_2', 'party_3', 'party_4'])).toEqual([1, 2, 2, 1, 2]);
      for (let i = 0; i < STEPS && m.clock.time < 60 && !m.isOver; i++) {
        for (const id of [...m.ready]) m.defer(id);
        const a = m.update(Math.max(m.untilNext(), 0.01));
        if (a?.isEnemy && a.command?.type === 'fight' && a.command.targetId) hit[Number(a.command.targetId.split('_')[1])]++;
        for (const c of party) c.currentHp = c.maxHp;
      }
    }
    const frontSet = (hit[0] + hit[3]) / 2, rearSet = (hit[1] + hit[2] + hit[4]) / 3;
    expect(rearSet / frontSet).toBeGreaterThan(1.6);
    expect(rearSet / frontSet).toBeLessThan(2.5);
  });

  it('the Row command in a Back Attack: the chosen row changes, the hero fights from the other, and its strike follows', () => {
    const s = battle(['ogre'], { formation: 'back' });
    const { m, party } = s;
    const moved = play(s, (a) => a.actorId === 'party_0' && a.command?.type === 'row', { slot: WAR, cmd: { type: 'row' } });
    expect(moved.messages.map((x) => x.text)).toContain(`${party[WAR].name} moves to the front.`);
    expect(m.rows.chosen('party_0')).toBe('rear');
    expect(party[WAR].row, 'the chosen row is kept after the battle').toBe('rear');
    expect(m.rows.hero('party_0')).toBe('front');
    expect(m.rows.weights(['party_0', 'party_3'])).toEqual([rules().frontWeight, rules().rearWeight]);
    const after = play(s, (a) => a.actorId === 'party_0' && a.command?.type === 'fight', { slot: WAR, cmd: { type: 'fight', targetId: 'enemy_0' } });
    expect(dealt(after)).toBe(strike(['ogre'], WAR, {}));   // the full strike of a normal battle's front
  });
});
