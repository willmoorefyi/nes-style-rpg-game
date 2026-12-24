/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16): the enemy layout of a Surrounded fight.
 * The party stands in the middle of the screen and the formation is split over its two sides. Each side is packed by
 * `computeEnemyLayoutAi` into SIDE_AREA, the part of the usual enemy area left of the party's line; the right side's
 * boxes are in the same coordinates and are drawn mirrored about the screen's middle (scenes/battle/fieldMirror.ts),
 * so on both sides the largest stand furthest from the party and a rear line stands behind its front. Pure.
 *
 * The split: the enemies are dealt from the widest box to the narrowest, each to the side that is narrower so far (the
 * left on a tie), so the two sides weigh about the same and a huge enemy has a side to itself when the rest can
 * balance it. A formation of one enemy stands on the left alone (its usual side): the party is not surrounded by one.
 */
import { computeEnemyLayoutAi, formationFits, type Area, type EnemyBox, type EnemyBoxInput } from './EnemyLayoutAi.js';

export type LayoutSide = 'left' | 'right';

/** The x of the party's line (the middle of the screen) and one side's area: its right edge stops 60 px short of the
 *  heroes' cells (160 px wide, centred on the line), as ENEMY_AREA stops 40 px short of the party's first slot. */
export const SIDE_PARTY_X = 960;
export const SIDE_AREA: Area = { x0: 80, x1: 820, y0: 200, y1: 745 };

/** The side of each enemy, in enemy order. */
export function splitSides(boxes: readonly EnemyBoxInput[]): LayoutSide[] {
  const sides: LayoutSide[] = boxes.map(() => 'left');
  const order = boxes.map((_, i) => i).sort((a, b) => boxes[b].w - boxes[a].w || a - b);
  let left = 0, right = 0;
  for (const i of order) {
    if (left <= right) left += boxes[i].w; else { right += boxes[i].w; sides[i] = 'right'; }
  }
  return sides;
}

/** The boxes of a Surrounded fight, in enemy order, each in its own side's coordinates, and the sides. */
export function computeSurroundedLayout(boxes: EnemyBoxInput[]): { boxes: EnemyBox[]; sides: LayoutSide[] } {
  const sides = splitSides(boxes);
  const out: EnemyBox[] = new Array(boxes.length);
  for (const side of ['left', 'right'] as const) {
    const idx = boxes.map((_, i) => i).filter((i) => sides[i] === side);
    if (idx.length === 0) continue;
    computeEnemyLayoutAi(idx.map((i) => boxes[i]), SIDE_AREA).forEach((b, k) => { out[idx[k]] = b; });
  }
  return { boxes: out, sides };
}

/** Both sides of the split lay out inside SIDE_AREA with no two enemies overlapping (`formationFits` a side). */
export function surroundedFits(boxes: EnemyBoxInput[]): boolean {
  const sides = splitSides(boxes);
  return (['left', 'right'] as const).every((side) => {
    const own = boxes.filter((_, i) => sides[i] === side);
    return own.length === 0 || formationFits(own, SIDE_AREA);
  });
}
