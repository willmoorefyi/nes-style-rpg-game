/**
 * A Remix battle's opening on gauges (docs/REMIX_ATB_CORE_PLAN.md 2): `openingFor`'s result (the classic roll) becomes
 * where the gauges start. Normal: each at a random share of a fill. Surprised: the enemies full, the heroes empty.
 * First strike: the heroes full and the enemies held at empty until every living hero's first action has started.
 */
import type { Opening } from '../openingRound.js';
import type { AtbClock } from './AtbClock.js';

/** Set the gauges; returns the heroes whose first action a first strike still waits for (empty otherwise). */
export function applyOpening(clock: AtbClock, opening: Opening, heroIds: readonly string[], enemyIds: readonly string[],
  openingMax: number, rng: () => number): Set<string> {
  if (opening === 'normal') {
    for (const id of [...heroIds, ...enemyIds]) clock.set(id, rng() * openingMax);
    return new Set();
  }
  const first = opening === 'first';
  for (const id of heroIds) clock.set(id, first ? 1 : 0);
  for (const id of enemyIds) {
    clock.set(id, first ? 0 : 1);
    clock.hold(id, first);
  }
  return new Set(first ? heroIds : []);
}

/** Take the hold off the enemies' gauges (the first strike's window is over). */
export function endFirstStrike(clock: AtbClock, enemyIds: readonly string[]): void {
  for (const id of enemyIds) clock.hold(id, false);
}
