/**
 * The timeline of a party member's Fight (pass RA, docs/REMIX_ATTACK_PLAN.md E3; moved out of
 * BattleAnimationController, which sits at its line ceiling): how the hero reaches its target, the frame it shows at
 * each moment of the advance and of the way back, and the frame the action resolves on.
 * A class without attack moves (the classic 12) is unchanged: the path is drawn at random for each Fight
 * (`pickAttackStyle`) unless `?attack=` forces one, with the path's own timing (attackChoreography.ts).
 * A class with moves plays the move it resolved to (weapon/moveChoreography.ts): the move's path, its sequence's
 * timing, no advance on `place`, and the action resolves as the step of its first effect starts. `?attack=` (a dev
 * override of every attack) wins over a move.
 */
import type { Container } from 'pixi.js';
import type { ResolvedMove } from '../../data/attackMoves.js';
import { advanceAt, advanceFrames, MIN_ATTACK_REACH, parseAttackOverride, pickAttackStyle, returnAt, RETURN_FRAMES,
  type AttackFrame, type AttackStyle } from './attackChoreography.js';
import { measureReach } from './actionHelpers.js';
import { moveAdvanceAt, moveAdvanceFrames, moveReturnAt, moveReturnFrames } from './weapon/moveChoreography.js';

const HOME: AttackFrame = { dx: 0, dy: 0, pose: 'ready' };

export class PartyAttackTimeline {
  /** The path of the current Fight (a `place` move keeps the last one: it is not read). */
  style: AttackStyle = 'lunge';
  override: AttackStyle | null = typeof location === 'undefined' ? null : parseAttackOverride(location.search);
  /** Random source for the path of a class without moves (tests inject a fixed one). */
  rng: () => number = Math.random;
  /** BA-9: how far this attack advances: from the attacker's place in line to the target's right edge. */
  reachPx = MIN_ATTACK_REACH;
  /** U3: how far down (or up, < 0) it moves to meet the target's feet row. */
  risePx = 0;
  /** The move this Fight plays, or null (a class without moves, or `?attack=`). */
  move: ResolvedMove | null = null;
  /** The last frame of the advance (where the way back starts from). */
  last: AttackFrame = HOME;

  /** A new action: the actor is at its place in line. */
  reset(): void {
    this.last = HOME;
    this.move = null;
  }

  /** A Fight starts: choose its path and measure its reach. `move`: what the actor's class and weapon resolve to. */
  begin(actor: Container, target: Container | null, move: ResolvedMove | null): void {
    this.move = this.override ? null : move;
    const path = this.move?.move.path;
    if (!path) this.style = this.override ?? pickAttackStyle(this.rng);
    else if (path !== 'place') this.style = path;
    ({ dx: this.reachPx, dy: this.risePx } = measureReach(actor, target));
  }

  /** Frames of the advance: the action resolves when they have passed. */
  get advanceFrames(): number {
    return this.move ? moveAdvanceFrames(this.move.move) : advanceFrames(this.style);
  }

  advanceAt(t: number, opts: { rise?: boolean }): AttackFrame {
    const reach = { dx: this.reachPx, dy: this.risePx };
    return this.move ? moveAdvanceAt(this.move.move, t, reach, opts) : advanceAt(this.style, t, reach, opts);
  }

  get returnFrames(): number {
    return this.move ? moveReturnFrames(this.move.move) : RETURN_FRAMES;
  }

  returnAt(t: number): AttackFrame {
    return this.move ? moveReturnAt(this.move.move, this.last, t) : returnAt(this.last, t, this.style);
  }
}
