/**
 * The balance harness's item step (tests/helpers/remixItems.ts; the balance pass of 2026-12-24,
 * docs/REMIX_BATTLE_SYSTEM_PLAN.md 15): the policies use the bag. Real data, tame enemies.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import type { BattleCommand } from '../../../src/battle/BattleCommands.js';
import type { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { Inventory } from '../../../src/entities/Inventory.js';
import { abilityBattle, step, tame } from '../../helpers/remixAbilityBattle.js';
import { chooseCommand } from '../../helpers/remixAtb.js';
import { ITEM_PLAN, STAGE_STOCK, chooseItem } from '../../helpers/remixItems.js';
import { installRemix, type PartyKey } from '../../helpers/remixKits.js';
import { chooseSkilled } from '../../helpers/remixSkilled.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

function bag(stock: Record<string, number>): Inventory {
  const inv = new Inventory();
  for (const [id, n] of Object.entries(stock)) inv.add(id, n);
  return inv;
}
const battle = (which: PartyKey, stock: Record<string, number>, stage: 2 | 5 = 5): { m: RemixBattleMachine; inv: Inventory } => {
  const inv = bag(stock);
  return { m: abilityBattle(stage, [tame('ogre')], 5, which, inv), inv };
};
const skilled = (m: RemixBattleMachine) => (id: string): BattleCommand => chooseSkilled(m, id);
/** Plays up to `n` staged actions and returns the first that used an item with success. */
function firstItem(m: RemixBattleMachine, n = 12): BattleCommand | null {
  for (let i = 0; i < n; i++) {
    const a = step(m, skilled(m));
    if (a.command?.type === 'item' && a.kind !== 'lost') return a.command;
  }
  return null;
}
const share = (m: RemixBattleMachine, i: number, s: number): void => { m.allParty[i].currentHp = Math.max(1, Math.floor(m.allParty[i].maxHp * s)); };

describe('the harness policies use the bag', () => {
  it(`party N (no healer): a hero under ${ITEM_PLAN.alone * 100} % of its HP is given a potion, and the potion is drunk`, () => {
    const { m, inv } = battle('N', { potion: 3 });
    share(m, 2, ITEM_PLAN.alone - 0.1);
    const before = m.allParty[2].currentHp;
    expect(firstItem(m)).toMatchObject({ type: 'item', itemId: 'potion', targetId: 'party_2' });
    expect(m.allParty[2].currentHp).toBeGreaterThan(before);
    expect(inv.getQuantity('potion')).toBe(2);
  });

  it('a hero above the threshold is left alone: nobody opens the bag', () => {
    const { m, inv } = battle('N', { potion: 3, hi_potion: 1, ether: 1, phoenix_down: 1 });
    share(m, 2, ITEM_PLAN.alone + 0.1);
    expect(firstItem(m, 8)).toBeNull();
    expect(inv.getQuantity('potion')).toBe(3);
  });

  it('a Hi-Potion goes first; while it cools the next hurt hero gets a Potion; while both cool nobody gets either', () => {
    const { m } = battle('N', { potion: 3, hi_potion: 2 });
    share(m, 0, 0.2);
    expect(firstItem(m)).toMatchObject({ itemId: 'hi_potion', targetId: 'party_0' });
    expect(m.itemReadyIn('hi_potion')).toBeGreaterThan(0);
    share(m, 1, 0.2);
    expect(chooseItem(m, 'party_3', false)).toMatchObject({ itemId: 'potion', targetId: 'party_1' });
    expect(firstItem(m)).toMatchObject({ itemId: 'potion', targetId: 'party_1' });
    share(m, 2, 0.2);
    expect(m.itemReadyIn('potion')).toBeGreaterThan(0);
    expect(chooseItem(m, 'party_3', false)).toBeNull();
  });

  it('a heal already queued for the hero counts: a second hero does not spend a potion on it', () => {
    const { m } = battle('N', { potion: 3 });
    share(m, 2, 0.2);
    while (m.ready.length < 2) m.update(m.untilNext());
    const [a, b] = m.ready;
    expect(m.submit(chooseSkilled(m, a))).toBe(true);
    expect(m.waitingActions.some((q) => q.command?.itemId === 'potion')).toBe(true);
    expect(chooseSkilled(m, b).type).not.toBe('item');
  });

  it(`party S (a healer lives): the bag opens only under ${ITEM_PLAN.healer * 100} %`, () => {
    const { m } = battle('S', { potion: 3 });
    share(m, 0, (ITEM_PLAN.alone + ITEM_PLAN.healer) / 2);
    expect(chooseItem(m, 'party_1', true)).toBeNull();
    expect(chooseItem(m, 'party_1', false)).toMatchObject({ itemId: 'potion', targetId: 'party_0' });
    share(m, 0, ITEM_PLAN.healer - 0.1);
    expect(chooseItem(m, 'party_1', true)).toMatchObject({ itemId: 'potion', targetId: 'party_0' });
  });

  it('a Phoenix Down raises the fallen when nobody can cast LIFE; a party with LIFE keeps the feather', () => {
    const n = battle('N', { phoenix_down: 1 });
    n.m.allParty[1].currentHp = 0;
    expect(firstItem(n.m)).toMatchObject({ itemId: 'phoenix_down', targetId: 'party_1' });
    expect(n.m.allParty[1].currentHp).toBeGreaterThan(0);
    const s = battle('S', { phoenix_down: 1 });
    s.m.allParty[1].currentHp = 0;
    expect(chooseItem(s.m, 'party_0', true)).toBeNull();
    expect(chooseSkilled(s.m, 'party_3')).toMatchObject({ type: 'magic', targetId: 'party_1' });
  });

  it('a mage that cannot pay for its strongest spell drinks an Ether; with points left it casts', () => {
    const { m } = battle('N', { ether: 1 });
    const mage = m.allParty[4];
    expect(chooseSkilled(m, 'party_4').type).toBe('magic');
    mage.mp = 0;
    expect(chooseSkilled(m, 'party_4')).toMatchObject({ type: 'item', itemId: 'ether', targetId: 'party_4' });
    expect(chooseItem(m, 'party_0', false)).toBeNull();   // the warrior has no pool
  });

  it('the `sensible` policy of a random fight drinks too', () => {
    const { m } = battle('N', { potion: 2 }, 2);
    share(m, 1, 0.2);
    expect(chooseCommand(m, 'party_0', 'sensible', () => 0.5, false)).toMatchObject({ type: 'item', itemId: 'potion', targetId: 'party_1' });
  });

  it('every stage has a stock, and it only grows', () => {
    for (let s = 2; s <= 8; s++) {
      for (const [id, n] of Object.entries(STAGE_STOCK[(s - 1) as 1])) expect(STAGE_STOCK[s as 2][id as 'potion'] ?? 0, `${id} at stage ${s}`).toBeGreaterThanOrEqual(n ?? 0);
    }
  });
});
