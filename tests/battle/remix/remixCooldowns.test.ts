/**
 * Abilities step A3 (docs/REMIX_ABILITIES_PLAN.md 5, 12.14, 15): item cooldowns. Party-wide by item id, in battle
 * seconds, from a use that succeeded; a worn item that casts has one too. Real data, the real machine.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import { ItemCooldowns, NOT_READY } from '../../../src/battle/remix/remixCooldowns.js';
import type { StagedAction } from '../../../src/battle/remix/remixTurn.js';
import { ItemRegistry } from '../../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import { Inventory } from '../../../src/entities/Inventory.js';
import { slotOf } from '../../../src/entities/EquipmentRules.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { atbRules } from '../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

function battle(potions = 5): { m: RemixBattleMachine; inv: Inventory; party: ReturnType<typeof remixParty> } {
  const party = remixParty('S', 3), inv = new Inventory();
  inv.add('potion', potions);
  const m = new RemixBattleMachine({ party, enemies: ['ogre', 'ogre'].map((e) => remixEnemy(enemyCopy(e), RemixWorld.rules)), spells: SPELLS, canRun: false, inventory: inv },
    atbRules(), mulberry32(11), RemixWorld.rules!.battle);
  m.startBattle(); m.begin();
  return { m, inv, party };
}
/** Run until `n` heroes are ready (everyone else defends), without submitting for them. */
function untilReady(m: RemixBattleMachine, n: number): string[] {
  while (!m.isOver && m.ready.length < n && m.clock.time < 90) m.update(m.untilNext());
  return [...m.ready];
}
/** Play until the hero's next action leaves the stage; the action. */
function play(m: RemixBattleMachine, heroId: string): StagedAction {
  for (;;) {
    const a = m.update(m.untilNext());
    if (a && !a.isEnemy && a.command?.actorId === heroId) return a;
    if (m.isOver || m.clock.time > 120) throw new Error('the action never played');
  }
}

describe('the rule (invariants)', () => {
  it('the data: potion 10, antidote 8, soft 20, hi_potion 18, ether 40, phoenix_down 30 seconds; a worn item 45', () => {
    expect(RemixWorld.rules!.battle!.items).toEqual({ cooldown: { potion: 10, antidote: 8, soft: 20, hi_potion: 18, ether: 40, phoenix_down: 30 }, worn: 45 });
  });

  it('a use that succeeds starts the cooldown; it counts battle time; an unlisted item and no rule have none', () => {
    let now = 5;
    const c = new ItemCooldowns({ cooldown: { potion: 10 }, worn: 45 }, () => now);
    const potion = { type: 'item' as const, actorId: 'party_0', itemId: 'potion' };
    expect(c.blocks(potion)).toBe(false);
    c.used(potion);
    expect(c.readyIn('potion')).toBe(10);
    now = 12.5;
    expect(c.readyIn('potion')).toBe(2.5);
    expect(c.blocks(potion)).toBe(true);
    now = 15;
    expect(c.blocks(potion)).toBe(false);
    c.used({ type: 'item', actorId: 'party_0', itemId: 'elixir' });
    expect(c.readyIn('elixir')).toBe(0);
    c.used({ type: 'magic', actorId: 'party_0', spellId: 'fire', viaItem: 'mage_staff' });
    expect(c.readyIn('mage_staff')).toBe(45);
    expect(c.blocks({ type: 'magic', actorId: 'party_1', spellId: 'fire', viaItem: 'mage_staff' })).toBe(true);
    expect(c.blocks({ type: 'magic', actorId: 'party_1', spellId: 'fire' })).toBe(false);
    const none = new ItemCooldowns(undefined, () => now);
    none.used(potion);
    expect(none.readyIn('potion')).toBe(0);
  });
});

describe('in the machine', () => {
  it('a potion that heals starts 10 s for the whole party: submit is refused while it runs, then accepted', () => {
    const { m, inv, party } = battle();
    const [a] = untilReady(m, 1);
    party[1].currentHp = 1;
    expect(m.itemReadyIn('potion')).toBe(0);
    expect(m.submit({ type: 'item', actorId: a, targetId: 'party_1', itemId: 'potion' })).toBe(true);
    play(m, a);
    expect(inv.getQuantity('potion')).toBe(4);
    expect(m.itemReadyIn('potion')).toBeGreaterThan(8);
    expect(m.itemReadyIn('potion')).toBeLessThanOrEqual(10);
    const [b] = untilReady(m, 1);
    party[1].currentHp = 1;
    expect(m.submit({ type: 'item', actorId: b, targetId: 'party_1', itemId: 'potion' })).toBe(false);
    expect(m.ready).toContain(b);
    const before = m.itemReadyIn('potion');
    m.listOpen = true;                       // Wait mode: a list stops battle time, and the number with it
    m.update(1);
    expect(m.itemReadyIn('potion')).toBe(before);
    m.listOpen = false;
    while (m.itemReadyIn('potion') > 0) m.update(0.25);
    expect(m.submit({ type: 'item', actorId: b, targetId: 'party_1', itemId: 'potion' })).toBe(true);
  });

  it('a use that fails (a full hero) starts none', () => {
    const { m, inv, party } = battle();
    const [a] = untilReady(m, 1);
    party[1].currentHp = party[1].maxHp;
    m.submit({ type: 'item', actorId: a, targetId: 'party_1', itemId: 'potion' });
    const act = play(m, a);
    expect(act.messages.map((x) => x.text).join(' ')).toMatch(/full HP/);
    expect(inv.getQuantity('potion')).toBe(5);
    expect(m.itemReadyIn('potion')).toBe(0);
  });

  it('two heroes queue the same item before the first resolves: the second plays "Not ready." and keeps its potion', () => {
    const { m, inv, party } = battle();
    const [a, b] = untilReady(m, 2);
    party[1].currentHp = 1; party[2].currentHp = 1;
    expect(m.submit({ type: 'item', actorId: a, targetId: 'party_1', itemId: 'potion' })).toBe(true);
    expect(m.submit({ type: 'item', actorId: b, targetId: 'party_2', itemId: 'potion' })).toBe(true);
    play(m, a);
    const second = play(m, b);
    expect(second.messages.map((x) => x.text)).toEqual([NOT_READY]);
    expect(inv.getQuantity('potion')).toBe(4);
    expect(m.freeItems('potion')).toBe(4);
  });

  it('a worn item that casts: 45 s from the cast, no MP, and a second cast is refused meanwhile', () => {
    const { m, party } = battle();
    const worn = ItemRegistry.getAllByType('weapon').find((i) => i.battleSpell && party.some((c) => c.canEquip(i)))!;
    const i = party.findIndex((c) => c.canEquip(worn)), hero = party[i], id = `party_${i}`;
    hero.equip(slotOf(worn)!, worn);
    const mp = hero.mp, cast = { type: 'magic' as const, actorId: id, spellId: worn.battleSpell!, viaItem: worn.id, targetId: m.livingEnemies[0].id };
    while (!m.ready.includes(id)) m.update(m.untilNext());
    expect(m.submit(cast)).toBe(true);
    play(m, id);
    expect(hero.mp).toBe(mp);
    expect(m.itemReadyIn(worn.id)).toBeGreaterThan(40);
    while (!m.ready.includes(id) && !m.isOver) m.update(m.untilNext());
    if (!m.isOver) expect(m.submit({ ...cast, targetId: m.livingEnemies[0].id })).toBe(m.itemReadyIn(worn.id) <= 0);
  });
});
