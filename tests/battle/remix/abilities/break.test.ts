/**
 * Abilities step A4a (docs/REMIX_ABILITIES_PLAN.md 6.3): Break. A strike at 0.75 of its damage; the target's armour loses
 * 30 % of its own armour points per stack, up to two, for the battle; cooldown two own turns. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixBattleMachine } from '../../../../src/battle/remix/RemixBattleMachine.js';
import { resolveRemixAttack } from '../../../../src/battle/remix/remixFight.js';
import type { StagedAction } from '../../../../src/battle/remix/remixTurn.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../../src/data/remix/remixBattle.js';
import { SPELLS, enemyCopy } from '../../../helpers/balanceData.js';
import { mulberry32 } from '../../../helpers/battlePolicies.js';
import { atbRules } from '../../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const WAR = 'party_0';
/** Party S at stage 3 against one armoured boss with HP to spare and no bite; everyone but the warrior defends. */
function battle(seed = 3): RemixBattleMachine {
  const foe = remixEnemy(enemyCopy('barrow_king'), RemixWorld.rules);
  const m = new RemixBattleMachine({ party: remixParty('S', 3), enemies: [{ ...foe, stats: { ...foe.stats, hp: 99999 }, attackScale: 0.01, spellScale: 0.01 }], spells: SPELLS, canRun: false },
    atbRules(), mulberry32(seed), RemixWorld.rules!.battle);
  m.startBattle(); m.begin();
  return m;
}
/** The warrior's next turn with `command` (false: its Fight); the others defend. Returns the action. */
function warriorTurn(m: RemixBattleMachine, ability: boolean): StagedAction {
  const foe = m.livingEnemies[0].id;
  for (;;) {
    for (const id of [...m.ready]) {
      if (id !== WAR) m.submit({ type: 'defend', actorId: id });
      else if (!m.submit(ability ? { type: 'ability', actorId: WAR, abilityId: 'break', targetId: foe } : { type: 'fight', actorId: WAR, targetId: foe })) throw new Error('refused');
    }
    const a = m.update(m.untilNext());
    if (a && a.actorId === WAR) return a;
    if (m.isOver || m.clock.time > 3000) throw new Error('no warrior turn');
  }
}
const landed = (a: StagedAction): boolean => a.damageEvents.length > 0;

describe('Break', () => {
  it('the record: warrior and knight, a strike at 0.75, 30 % of the armour a stack, two stacks, cooldown 2', () => {
    const b = RemixWorld.rules!.battle!.abilities!.find((a) => a.id === 'break')!;
    expect(b).toMatchObject({ classes: ['warrior', 'knight'], effect: 'break', target: 'enemy', power: 0.75, armour: 0.3, stacks: 2, cooldown: 2 });
  });

  it('a Break that lands adds a stack and says so; the third adds none; a miss adds none', () => {
    const m = battle(), foe = m.livingEnemies[0].id;
    let stacks = 0, breaks = 0;
    while (breaks < 6) {
      if (m.abilities.turnsLeft(WAR, 'break') > 0) { warriorTurn(m, false); continue; }
      const a = warriorTurn(m, true);
      breaks++;
      if (landed(a)) stacks = Math.min(2, stacks + 1);
      expect(m.abilities.breakStacks(foe)).toBe(stacks);
      expect(a.messages.some((x) => /armour breaks! \(\d\)$/.test(x.text))).toBe(landed(a));
      expect(a.abilityName).toBe('Break');
    }
    expect(stacks).toBe(2);
  });

  it('the cooldown is two own turns: refused on the next two, ready on the third', () => {
    const m = battle(), foe = m.livingEnemies[0].id;
    warriorTurn(m, true);
    for (const left of [2, 1]) {
      while (!m.ready.includes(WAR)) m.update(m.untilNext());
      expect(m.abilities.turnsLeft(WAR, 'break')).toBe(left);
      expect(m.submit({ type: 'ability', actorId: WAR, abilityId: 'break', targetId: foe })).toBe(false);
      warriorTurn(m, false);
    }
    while (!m.ready.includes(WAR)) m.update(m.untilNext());
    expect(m.abilities.turnsLeft(WAR, 'break')).toBe(0);
    expect(m.submit({ type: 'ability', actorId: WAR, abilityId: 'break', targetId: foe })).toBe(true);
  });

  it('each stack takes 30 % of the copy\'s own armour from every hero\'s strike: the mean hit grows stack by stack', () => {
    const m = battle(), foe = m.livingEnemies[0], [war, , monk] = m.allParty;
    expect(foe.data.armour).toBeGreaterThanOrEqual(40);
    const mean = (stacks: number, who = war): number => {
      const rng = mulberry32(99);
      let sum = 0;
      for (let i = 0; i < 400; i++) sum += resolveRemixAttack(who, foe, rng, { armour: 1 - 0.3 * stacks, hit: 0 }).damage;
      return sum / 400;
    };
    const byStack = [0, 1, 2].map((s) => mean(s));
    for (let s = 1; s <= 2; s++) expect(byStack[s]).toBeGreaterThan(byStack[s - 1]);
    expect(mean(2, monk)).toBeGreaterThan(mean(0, monk));
    for (let i = 0; i < 3; i++) m.abilities.breakArmour(foe.id, m.abilities.byId('break')!);
    expect(m.abilities.strike('party_2', foe.id).armour).toBeCloseTo(0.4);
    expect(m.abilities.strike('party_2', 'enemy_9').armour).toBe(1);
  });

  it('the Break strike deals 0.75 of what the same roll deals as a Fight', () => {
    const fight = warriorTurn(battle(8), false), brk = warriorTurn(battle(8), true);
    expect(landed(fight) && landed(brk)).toBe(true);
    expect(brk.damageEvents[0].damage).toBe(Math.max(1, Math.floor(fight.damageEvents[0].damage * 0.75)));
  });

  it('a class without it cannot use it: the turn is lost', () => {
    const m = battle();
    while (!m.ready.includes('party_2')) { for (const id of [...m.ready]) m.submit({ type: 'defend', actorId: id }); m.update(m.untilNext()); }
    m.submit({ type: 'ability', actorId: 'party_2', abilityId: 'break', targetId: m.livingEnemies[0].id });
    let a: StagedAction | null = null;
    while (!a || a.actorId !== 'party_2') { for (const id of [...m.ready]) m.submit({ type: 'defend', actorId: id }); a = m.update(m.untilNext()); }
    expect(a.messages.map((x) => x.text)).toContain('Nothing happens.');
    expect(m.abilities.breakStacks(m.livingEnemies[0].id)).toBe(0);
  });
});
