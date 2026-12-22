/**
 * Who acts next (docs/REMIX_ATB_CORE_PLAN.md 2): the order of the next actors from the clock's state, for a policy and
 * later the timeline. Pure: it draws nothing and changes nothing. A model, not a promise: it takes every action for
 * the mean stage time and knows nothing of what the actors will choose.
 */
export interface PredictUnit {
  id: string;
  /** 0 to 100. */
  gauge: number;
  /** Seconds an empty gauge takes to fill (Infinity: out of play). */
  fillSeconds: number;
}

/**
 * The next `count` actors. `waiting` are those already in line (the queue's order, the actor on stage first); each
 * action takes `stageSeconds`, during which the others go on filling, and its actor starts again from empty.
 * `firstSeconds`: what is left of the action on stage (the first of `waiting`), when one is.
 */
export function predictOrder(units: readonly PredictUnit[], waiting: readonly string[], stageSeconds: number, count: number,
  firstSeconds?: number): string[] {
  const left = new Map(units.filter((u) => Number.isFinite(u.fillSeconds)).map((u) => [u.id, ((100 - u.gauge) / 100) * u.fillSeconds]));
  const fill = new Map(units.map((u) => [u.id, u.fillSeconds]));
  const line = waiting.filter((id) => left.has(id));
  for (const id of line) left.set(id, 0);
  const order: string[] = [];
  while (order.length < count && left.size > 0) {
    let next = line.shift();
    if (next === undefined) {
      const soonest = [...left].sort((a, b) => a[1] - b[1])[0];
      next = soonest[0];
      const wait = soonest[1];
      if (wait > 0) for (const [id, t] of left) left.set(id, t - wait);
    }
    order.push(next);
    const took = order.length === 1 && firstSeconds !== undefined ? firstSeconds : stageSeconds;
    for (const [id, t] of left) left.set(id, t - took);   // below zero: full that long ago, so the first to fill goes first
    left.set(next, fill.get(next) ?? Infinity);
  }
  return order;
}
