/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.2, E5, E7; moved out of moveStage.ts for pass RA-F, which sits at the file
 * guideline): a move's hit effect over the enemies the attack damaged.
 * A `place: dual` move has two weapons. An effect without a `hand` is both hands' on the same step: drawn at the
 * target, and again `places.dual.effectOffset` away when the off hand holds an item. An effect with a `hand`
 * (pass RA-F: each weapon swings on its own step) is drawn once: `main` at the target; `off` at the offset, in the
 * off-hand item's tint, and not at all with an empty off hand.
 */
import type { Container } from 'pixi.js';
import type { MoveEffect } from '../../../types/attackMoves.js';
import type { ResolvedMove } from '../../../data/attackMoves.js';
import type { BattleEffects } from '../BattleEffects.js';
import type { PartySpriteView } from '../partySpriteView.js';
import { heroRect, type HeroBox } from '../heroBody.js';
import { colossusAt } from '../colossus/colossusProxy.js';
import { hitEffect } from './hitEffects.js';
import { effectTint } from './profileEffects.js';

/** Frames a hit effect stays (the classic slash's). */
export const HIT_EFFECT_FRAMES = 12;

/** The box an effect (or a projectile) aims at: the sprite's body, a colossus's slash box. */
export const targetBox = (s: Container): HeroBox => colossusAt(s)?.slashBox() ?? heroRect(s);

/** Draw effect `e` of member `i`'s move over each of `hits`. */
export function landEffect(effects: BattleEffects, party: PartySpriteView | undefined, i: number, move: ResolvedMove,
  e: MoveEffect, hits: readonly Container[]): void {
  const off = move.move.place === 'dual' ? party?.offhandOf(i) ?? null : null;
  const [ox, oy] = party?.motion?.places?.dual.effectOffset ?? [0, 0];
  const main = e.hand !== 'off';
  const second = e.hand !== 'main' && !!off;
  for (const s of hits) {
    const box = targetBox(s);
    if (main) effects.addFlash(hitEffect(e.effect, box, effectTint(party?.weaponOf(i) ?? null)), HIT_EFFECT_FRAMES, undefined, s);
    if (second) effects.addFlash(hitEffect(e.effect, { ...box, x: box.x + ox, y: box.y + oy }, effectTint(off)), HIT_EFFECT_FRAMES, undefined, s);
  }
}
