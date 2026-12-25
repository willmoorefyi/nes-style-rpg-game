/**
 * Consumables in the Remix balance harness (the balance pass of 2026-12-24, docs/REMIX_BATTLE_SYSTEM_PLAN.md 17): the
 * stock a party plausibly carries into a fight at each gear stage, and the item step every ATB policy shares. The
 * step respects the cooldowns of abilities step A3 (`machine.itemReadyIn`) and the units other queued commands hold
 * (`machine.freeItems`).
 */
import type { BattleCommand } from '../../src/battle/BattleCommands.js';
import type { RemixBattleMachine } from '../../src/battle/remix/RemixBattleMachine.js';
import type { Character } from '../../src/entities/Character.js';
import { SPELLS } from './balanceData.js';
import type { Stage } from './remixKits.js';

export type Stock = Partial<Record<'potion' | 'hi_potion' | 'ether' | 'phoenix_down', number>>;

/** What a party has in its bag when it reaches a boss. Potions are bought (60 G; every Remix item shop), Ethers are
 *  bought from Elfheim on (150 G); Phoenix Downs are not sold: they come from chests (the Marsh Cave on; about 40 in
 *  the world) and from Steal, so a party holds a few. Hi-Potions come from the same chests and, once Matoya sees again
 *  (after Astos, the stage 3 boss), from her brew: 2 Potions and 1,000 G a bottle, 5 a batch, a batch every 20 battles
 *  won (`assets/data/remix/brew.yaml`). So stage 3 holds its one chest bottle, stage 4 a batch, and later stages what
 *  a party that sails back to her cave now and then keeps (plan section 17, "The bag after Matoya's brew").
 *  A guess at a careful player, not a measurement. */
export const STAGE_STOCK: Record<Stage, Stock> = {
  1: { potion: 6 },
  2: { potion: 10 },
  3: { potion: 15, hi_potion: 1, ether: 2, phoenix_down: 1 },
  4: { potion: 20, hi_potion: 5, ether: 3, phoenix_down: 1 },
  5: { potion: 25, hi_potion: 8, ether: 4, phoenix_down: 2 },
  6: { potion: 30, hi_potion: 10, ether: 5, phoenix_down: 2 },
  7: { potion: 30, hi_potion: 12, ether: 6, phoenix_down: 3 },
  8: { potion: 30, hi_potion: 15, ether: 6, phoenix_down: 3 },
};

export interface ItemPlan {
  /** A hero under this share of its HP is given a potion when no living ally can cast a heal. */
  alone: number;
  /** The same when a healer lives but no heal is on its way to the hero (0: the healer is waited for). */
  healer: number;
  /** A Phoenix Down on a fallen hero when nobody living can cast LIFE. */
  revive: boolean;
  /** A mage that cannot pay for its strongest damage or healing spell drinks an Ether. */
  ether: boolean;
}
/** Fitted on the reference bosses (plan section 17): the thresholds that won most for parties S, R and N together. */
export const ITEM_PLAN: ItemPlan = { alone: 0.5, healer: 0.3, revive: true, ether: true };

const CASTS = SPELLS.filter((s) => s.effect === 'damage' || s.effect === 'damage_holy' || s.effect === 'heal');
const LIFE = SPELLS.filter((s) => s.effect === 'revive');
const knows = (c: Character, id: string): boolean => c.getLearnedSpells().some((l) => l.spellId === id);
/** A mage whose pool no longer pays for the strongest damage or healing spell it knows. */
function dry(c: Character): boolean {
  const top = CASTS.filter((s) => knows(c, s.id)).sort((a, b) => b.level - a.level)[0];
  return c.maxMp > 0 && !!top && !c.hasCharges(top.level);
}

/** The item `id`'s hero should use now, or null. `healer`: a living ally can still cast a heal (the caller's policy
 *  knows which spells it casts). Order: a Phoenix Down on the fallen, a Hi-Potion or a Potion on the most hurt, an Ether
 *  for the hero itself. */
export function chooseItem(m: RemixBattleMachine, id: string, healer: boolean, plan: ItemPlan = ITEM_PLAN): BattleCommand | null {
  const party = m.allParty, actor = party[Number(id.split('_')[1])];
  const pid = (c: Character): string => m.getPartyId(party.indexOf(c));
  const usable = (item: string): boolean => m.freeItems(item) > 0 && m.itemReadyIn(item) <= 0;
  const coming = m.waitingActions.map((q) => q.command).filter((c): c is BattleCommand => !!c);
  const tended = (c: Character): boolean => coming.some((q) => (q.type === 'magic' || q.type === 'item') && (q.targetId === pid(c)
    || (q.type === 'magic' && !q.targetId && SPELLS.some((s) => s.id === q.spellId && s.effect === 'heal' && s.targeting === 'all_allies'))));
  const use = (itemId: string, target: Character): BattleCommand => ({ type: 'item', actorId: id, targetId: pid(target), itemId });
  const living = party.filter((c) => c.currentHp > 0);
  const fallen = party.find((c) => c.currentHp <= 0 && !tended(c));
  const lifeCaster = living.some((c) => LIFE.some((s) => knows(c, s.id) && c.hasCharges(s.level)));
  if (plan.revive && fallen && !lifeCaster && usable('phoenix_down')) return use('phoenix_down', fallen);
  const hurt = [...living].sort((a, b) => a.currentHp / a.maxHp - b.currentHp / b.maxHp)[0];
  if (hurt && hurt.currentHp / hurt.maxHp < (healer ? plan.healer : plan.alone) && !tended(hurt)) {
    const drink = ['hi_potion', 'potion'].find(usable);
    if (drink) return use(drink, hurt);
  }
  if (plan.ether && dry(actor) && usable('ether')) return use('ether', actor);
  return null;
}
