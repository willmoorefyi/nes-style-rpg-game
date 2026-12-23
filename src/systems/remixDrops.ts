/**
 * Pass RP (docs/REMIX_PLACEMENT_PLAN.md 6): a Remix monster drop. Pure: a won battle rolls once, 1 in `chance`, for
 * each distinct monster kind of the formation that the table lists, in formation order; the first success wins, so a
 * battle gives one drop at most.
 */
import type { RemixDrops } from '../types/remix.js';
import { itemPhrase, leftBehindText } from './pickupText.js';

export interface Drop { enemyId: string; item: string }

/** Pass RP2: "The Goblin dropped a Short Bow!", and the classic full-bag line after it when it cannot be carried. */
export function dropLines(enemyName: string, item: string, carried: boolean): string[] {
  const line = `The ${enemyName} dropped ${itemPhrase(item)}!`;
  return carried ? [line] : [line, leftBehindText(item)];
}

export function rollDrop(enemyIds: readonly string[], table: RemixDrops | null, rng: () => number): Drop | null {
  if (!table || !(table.chance > 0)) return null;
  for (const id of new Set(enemyIds)) {
    const item = table.drops[id];
    if (item && rng() < 1 / table.chance) return { enemyId: id, item };
  }
  return null;
}
