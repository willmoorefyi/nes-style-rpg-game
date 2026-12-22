/**
 * Abilities step A4a (docs/REMIX_ABILITIES_PLAN.md 6.2): the battle's ability state and the machine's part: cooldowns
 * in own turns, a refused submit, a target that fell, the state cleared at the end, no abilities without the file.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import { AbilityState } from '../../../src/battle/remix/remixAbilityState.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import type { RemixAbility } from '../../../src/types/remix.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { atbRules } from '../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const BREAK: RemixAbility = { id: 'break', name: 'Break', classes: ['warrior'], effect: 'break', target: 'enemy', cooldown: 2, armour: 0.3, stacks: 2 };
const SHOUT: RemixAbility = { id: 'shout', name: 'Shout', classes: ['barbarian'], effect: 'shout', target: 'allies', cooldown: 5 };

describe('AbilityState', () => {
  it('a cooldown counts the hero\'s own later turns, not the turn it was used on, and not another hero\'s', () => {
    const s = new AbilityState([BREAK, SHOUT]);
    s.turnStarts('party_0');
    s.used('party_0', BREAK);
    expect(s.turnsLeft('party_0', 'break')).toBe(2);
    s.turnStarts('party_1');
    expect(s.turnsLeft('party_0', 'break')).toBe(2);
    s.turnStarts('party_0');
    expect(s.turnsLeft('party_0', 'break')).toBe(1);
    s.turnStarts('party_0');
    expect(s.turnsLeft('party_0', 'break')).toBe(0);
    expect(s.turnsLeft('party_1', 'break')).toBe(0);
  });

  it('Break stacks stop at the record\'s most and take their share of the armour; a drop clears them', () => {
    const s = new AbilityState([BREAK]);
    expect([1, 2, 3].map(() => s.breakArmour('enemy_0', BREAK))).toEqual([1, 2, 2]);
    expect(s.strike('party_3', 'enemy_0').armour).toBeCloseTo(0.4);
    s.drop('enemy_0');
    expect(s.strike('party_3', 'enemy_0')).toEqual({ armour: 1, hit: 0, damage: 1 });
  });

  it('a second Shout renews the aim, it does not add; a class\'s abilities come in the file\'s order', () => {
    const s = new AbilityState([BREAK, SHOUT]);
    s.raiseAim('party_0', 20, 1.3, 3);
    s.turnStarts('party_0');
    s.raiseAim('party_0', 20, 1.3, 3);
    expect(s.strike('party_0', 'enemy_0')).toEqual({ armour: 1, hit: 20, damage: 1.3 });
    for (let i = 0; i < 3; i++) s.turnStarts('party_0');
    expect(s.aimOf('party_0')).toBe(20);
    s.turnStarts('party_0');
    expect(s.aimOf('party_0')).toBe(0);
    expect(s.of('warrior').map((a) => a.id)).toEqual(['break']);
    expect(s.of('thief')).toEqual([]);
  });
});

describe('in the machine', () => {
  const battle = (foes: string[], rules = RemixWorld.rules!.battle): RemixBattleMachine => {
    const m = new RemixBattleMachine({ party: remixParty('S', 3), enemies: foes.map((e) => remixEnemy(enemyCopy(e), RemixWorld.rules)), spells: SPELLS, canRun: false },
      atbRules(), mulberry32(21), rules);
    m.startBattle(); m.begin();
    return m;
  };

  it('a Break aimed at an enemy that fell while it waited lands on a living one', () => {
    const m = battle(['ogre', 'ogre']);
    while (!m.ready.includes('party_0')) m.update(m.untilNext());
    const [first, second] = m.livingEnemies;
    m.submit({ type: 'ability', actorId: 'party_0', abilityId: 'break', targetId: first.id });
    first.currentHp = 0;
    let a = m.update(m.untilNext());
    while (!a || a.actorId !== 'party_0') a = m.update(m.untilNext());
    expect(a.command?.targetId).toBe(second.id);
  });

  it('the state is cleared when the battle ends', () => {
    const m = battle(['ogre']);
    m.abilities.raiseAim('party_0', 20, 1.3, 3);
    m.abilities.breakArmour('enemy_0', BREAK);
    m.abilities.used('party_0', BREAK);
    while (!m.isOver) {
      if (m.livingEnemies.length > 0) for (const id of [...m.ready]) m.submit({ type: 'fight', actorId: id, targetId: m.livingEnemies[0].id });
      m.update(m.untilNext());
    }
    expect([m.abilities.aimOf('party_0'), m.abilities.breakStacks('enemy_0'), m.abilities.turnsLeft('party_0', 'break')]).toEqual([0, 0, 0]);
  });

  it('with no ability records no class has one and an ability command loses the turn', () => {
    const m = battle(['ogre'], { ...RemixWorld.rules!.battle!, abilities: undefined });
    expect(m.abilities.any).toBe(false);
    expect(m.abilities.of('warrior')).toEqual([]);
    while (!m.ready.includes('party_0')) m.update(m.untilNext());
    m.submit({ type: 'ability', actorId: 'party_0', abilityId: 'break', targetId: m.livingEnemies[0].id });
    let a = m.update(m.untilNext());
    while (!a || a.actorId !== 'party_0') a = m.update(m.untilNext());
    expect(a.messages.map((x) => x.text)).toEqual(['Nothing happens.']);
  });
});
