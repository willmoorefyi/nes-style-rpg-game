/**
 * The brew's rules (the user's ruling of 2026-12-24; Remix only): a bottle takes the rule's items and gold and gives
 * one of its item; a batch is `batch` bottles; `battles` battles won after the first bottle of a batch is sold the pot
 * is full again (a partly sold batch refills too). The state is three numbers among the game flags, so a save, a load
 * and a battle retry carry it with no code of their own.
 */
import type { GameFlags } from '../core/GameFlags.js';
import type { Inventory } from '../entities/Inventory.js';
import type { RemixBrew } from '../types/remix.js';

/** Battles won in this playthrough (counted in Remix only). */
export const BATTLES_WON_FLAG = 'REMIX_BATTLES_WON';
/** Bottles sold of the current batch, and the battles won when its first bottle was sold. */
export const BREW_SOLD_FLAG = 'REMIX_BREW_SOLD';
export const BREW_SINCE_FLAG = 'REMIX_BREW_SINCE';

const num = (flags: GameFlags, key: string): number => {
  const v = flags.get<number>(key);
  return typeof v === 'number' && Number.isFinite(v) ? v : 0;
};

export const battlesWon = (flags: GameFlags): number => num(flags, BATTLES_WON_FLAG);

/** A battle was won (BattleTrigger, in Remix). */
export function countBattleWon(flags: GameFlags): void {
  flags.set(BATTLES_WON_FLAG, battlesWon(flags) + 1);
}

export interface BrewState {
  /** Bottles left in the pot. */
  left: number;
  /** Battles still to win before the pot is full again (0: it is full, nothing is awaited). */
  wait: number;
}

export function brewState(rule: RemixBrew, flags: GameFlags): BrewState {
  const sold = Math.min(num(flags, BREW_SOLD_FLAG), rule.batch);
  const wait = sold > 0 ? rule.battles - (battlesWon(flags) - num(flags, BREW_SINCE_FLAG)) : 0;
  return wait > 0 ? { left: rule.batch - sold, wait } : { left: rule.batch, wait: 0 };
}

export type BrewRefusal = 'soldOut' | 'item' | 'gold' | 'bag';

export interface BrewPurse {
  flags: GameFlags;
  inventory: Inventory;
  party: { gold: number; spendGold(n: number): boolean };
}

/** Why a bottle cannot be had now, or null. */
export function brewRefusal(rule: RemixBrew, p: BrewPurse): BrewRefusal | null {
  if (brewState(rule, p.flags).left <= 0) return 'soldOut';
  if (p.inventory.getQuantity(rule.takes.item) < rule.takes.count) return 'item';
  if (p.party.gold < rule.takes.gold) return 'gold';
  if (!p.inventory.canAdd(rule.gives)) return 'bag';
  return null;
}

/** Brew one bottle: all or nothing. Returns the refusal, or null when the bottle is in the bag. */
export function brewBottle(rule: RemixBrew, p: BrewPurse): BrewRefusal | null {
  const refusal = brewRefusal(rule, p);
  if (refusal) return refusal;
  const fresh = brewState(rule, p.flags).wait === 0;   // the first bottle of a batch starts the count
  if (!p.party.spendGold(rule.takes.gold)) return 'gold';
  p.inventory.remove(rule.takes.item, rule.takes.count);
  p.inventory.add(rule.gives, 1);
  if (fresh) p.flags.set(BREW_SINCE_FLAG, battlesWon(p.flags));
  p.flags.set(BREW_SOLD_FLAG, (fresh ? 0 : Math.min(num(p.flags, BREW_SOLD_FLAG), rule.batch)) + 1);
  return null;
}
