/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16): the target cursor on a two-sided field (a
 * Surrounded fight). Up and down run through the left side's enemies and then the right side's (each in enemy order),
 * wrapping from the last to the first, so every enemy is reached with two keys; left and right cross to the enemy of
 * the other side nearest in height. Pure.
 */
export type FieldSide = 'left' | 'right';
/** The side enemy `spriteIndex` stands on. */
export type TargetSides = (spriteIndex: number) => FieldSide;

interface Target { id: string; spriteIndex: number }

/** The targets in cursor order: the left side first (no sides: as given). */
export function bySide<T extends Target>(targets: T[], sides: TargetSides | null): T[] {
  if (!sides) return targets;
  return [...targets.filter((t) => sides(t.spriteIndex) === 'left'), ...targets.filter((t) => sides(t.spriteIndex) === 'right')];
}

/** The index the cursor takes for a press of `key` from `index`: the target of the `key` side nearest in `y`; the same
 *  index when the cursor is on that side already or nothing stands there. */
export function acrossIndex(targets: readonly Target[], index: number, key: FieldSide, sides: TargetSides, y: (spriteIndex: number) => number): number {
  const from = targets[index];
  if (!from || sides(from.spriteIndex) === key) return index;
  let best = index, gap = Infinity;
  targets.forEach((t, i) => {
    const d = Math.abs(y(t.spriteIndex) - y(from.spriteIndex));
    if (sides(t.spriteIndex) === key && d < gap) { best = i; gap = d; }
  });
  return best;
}
