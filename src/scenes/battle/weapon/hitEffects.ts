/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md E5): the drawing of each hit effect of a move, over the target's box. `slash` is
 * the classic three strokes (slashEffect.ts); the others are drawn here in the same two-tone stroke (a wide white
 * under a narrow warm one) until the art pass gives them sprites. The caller tints, fades and removes the Graphics
 * (BattleEffects.addFlash).
 */
import { Graphics } from 'pixi.js';
import type { HitEffectName } from '../../../types/weapons.js';
import type { Box } from './gripPlacement.js';
import { slashEffect } from '../slashEffect.js';

type Line = [number, number, number, number];
/** Each effect's strokes in the unit box (-1 .. 1 about the target's centre, y down). */
const LINES: Record<Exclude<HitEffectName, 'slash'>, Line[]> = {
  impact: [[-0.7, -0.7, -0.25, -0.25], [0.7, -0.7, 0.25, -0.25], [-0.7, 0.7, -0.25, 0.25], [0.7, 0.7, 0.25, 0.25], [0, -0.9, 0, -0.35], [0, 0.9, 0, 0.35]],
  stab: [[0.9, 0, -0.9, 0], [-0.9, 0, -0.55, -0.22], [-0.9, 0, -0.55, 0.22]],
  blunt: [[-0.5, -0.5, 0.5, -0.5], [0.5, -0.5, 0.5, 0.5], [0.5, 0.5, -0.5, 0.5], [-0.5, 0.5, -0.5, -0.5]],
  whip: [[0.9, -0.6, 0.3, -0.1], [0.3, -0.1, -0.3, -0.3], [-0.3, -0.3, -0.9, 0.5]],
  punch: [[-0.3, -0.3, 0.3, 0.3], [0.3, -0.3, -0.3, 0.3], [0, -0.8, 0, -0.5], [0, 0.8, 0, 0.5], [-0.8, 0, -0.5, 0], [0.8, 0, 0.5, 0]],
  claw: [[0.2, -0.8, -0.6, 0.6], [0.5, -0.8, -0.3, 0.6], [0.8, -0.8, 0, 0.6], [1.1, -0.8, 0.3, 0.6]],
  arrow: [[0.6, 0, -0.2, 0], [-0.2, 0, 0.1, -0.2], [-0.2, 0, 0.1, 0.2]],
  shot: [[-0.25, 0, 0.25, 0], [0, -0.25, 0, 0.25], [-0.5, -0.5, -0.3, -0.3], [0.5, -0.5, 0.3, -0.3], [-0.5, 0.5, -0.3, 0.3], [0.5, 0.5, 0.3, 0.3]],
};

/** The Graphics of `effect` over `target` (its box in the effects layer's space), tinted `tint`. */
export function hitEffect(effect: HitEffectName, target: Box, tint = 0xffffff): Graphics {
  const g = effect === 'slash' ? slashEffect(target) : strokes(LINES[effect], target);
  g.tint = tint;
  g.label = `hit.${effect}`;
  return g;
}

function strokes(lines: readonly Line[], target: Box): Graphics {
  const w = Math.max(48, target.width);
  const h = Math.max(48, target.height);
  const cx = target.x + w / 2;
  const cy = target.y + h / 2;
  const r = Math.min(w, h) * 0.45;
  const g = new Graphics();
  for (const [x0, y0, x1, y1] of lines) g.moveTo(cx + x0 * r, cy + y0 * r).lineTo(cx + x1 * r, cy + y1 * r);
  g.stroke({ width: 10, color: 0xffffff, alpha: 0.9 });
  for (const [x0, y0, x1, y1] of lines) g.moveTo(cx + x0 * r, cy + y0 * r).lineTo(cx + x1 * r, cy + y1 * r);
  g.stroke({ width: 4, color: 0xfff2a0, alpha: 1 });
  return g;
}
