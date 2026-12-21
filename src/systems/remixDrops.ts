/**
 * Pass RP (docs/REMIX_PLACEMENT_PLAN.md 6): a Remix monster drop. Pure: a won battle rolls once, 1 in `chance`, for
 * each distinct monster kind of the formation that the table lists, in formation order; the first success wins, so a
 * battle gives one drop at most.
 */
import type { RemixDrops } from '../types/remix.js';

export function rollDrop(enemyIds: readonly string[], table: RemixDrops | null, rng: () => number): string | null {
  if (!table || !(table.chance > 0)) return null;
  for (const id of new Set(enemyIds)) {
    const item = table.drops[id];
    if (item && rng() < 1 / table.chance) return item;
  }
  return null;
}
