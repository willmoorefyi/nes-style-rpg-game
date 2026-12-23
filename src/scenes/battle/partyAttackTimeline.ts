/**
 * The timeline of a party member's Fight (pass RA, docs/REMIX_ATTACK_PLAN.md E3; moved out of
 * BattleAnimationController, which sits at its line ceiling): how the hero reaches its target, the frame it shows at
 * each moment of the advance and of the way back, and the frame the action resolves on.
 * A class without attack moves (the classic 12) is unchanged: the path is drawn at random for each Fight
 * (`pickAttackStyle`) unless `?attack=` forces one, with the path's own timing (attackChoreography.ts).
 * A class with moves plays the move it resolved to (weapon/moveChoreography.ts): the move's path, its sequence's
 * timing, no advance on `place`, and the action resolves as the step of its first effect starts. `?attack=` (a dev
 * override of every attack) wins over a move.
 * Pass RA E4 to E6: the move's stage (weapon/moveStage.ts) is told each step as it starts, so it shows the step's
 * overlay state, its projectile and its hit effects; a move whose first effect is on `arrival` resolves when its
 * projectile has flown (the hero holds the key it left on meanwhile).
 * Pass RA3: the steps after the hit step play while the result is shown (the stage, on the battle's frame clock:
 * the hit step for its own frames, then each later step), so a later effect lands as its step starts; the way back
 * then plays only what is left of them. Without a stage they all play on the way back, as in RA1.
 * Pass RA-F: the action is computed as the hit step starts (`resolved`: the stage learns what it damaged at once, so
 * each effect is drawn on its own step and none on a miss) and presented as the move's `resolve` step starts
 * (`resolved` returns the frames until then; without a later `resolve`: 0, the same frame). A frame that shows a
 * move's key names it to the stage, so a key beyond the third is shown by its frame name.
 */
import type { Container } from 'pixi.js';
import type { DamageEvent } from '../../battle/BattleStateMachine.js';
import { resolvesOnArrival, type ResolvedMove } from '../../data/attackMoves.js';
import type { MoveStage } from './weapon/moveStage.js';
import { advanceAt, advanceFrames, MIN_ATTACK_REACH, parseAttackOverride, pickAttackStyle, returnAt, RETURN_FRAMES,
  type AttackFrame, type AttackStyle } from './attackChoreography.js';
import { measureReach } from './actionHelpers.js';
import { moveAdvanceAt, moveAdvanceFrames, moveReturnAt, moveReturnFrames, moveStepAt, presentDelay, type KeyedFrame } from './weapon/moveChoreography.js';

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
  /** What a move shows beside the hero's frames (the controller sets it; none: frames only). */
  stage: MoveStage | null = null;
  /** Frames the action waits for the projectile after its step has started (0: it resolves on a step). */
  private flight = 0;
  /** Frames of the steps after the hit the stage played while the result was shown (null: the hero has not started back). */
  private played: number | null = null;

  /** A new action (or the end of one): the actor is at its place in line, nothing of a move is left on screen. */
  reset(): void {
    this.last = HOME;
    this.move = null;
    this.flight = 0;
    this.played = null;
    this.stage?.end();
  }

  /** A Fight starts: choose its path and measure its reach. `move`: what the actor's class and weapon resolve to. */
  /** `ranged` (pass RG): a class without moves whose weapon's profile does not advance (a thrown chakram, a bow, a
   *  gun) attacks from its place (rangedChoreography.ts), whatever `?attack=` says. */
  begin(actor: Container, target: Container | null, move: ResolvedMove | null, ranged = false): void {
    this.move = this.override ? null : move;
    const path = this.move?.move.path;
    if (!path) this.style = ranged && !move ? 'ranged' : this.override ?? pickAttackStyle(this.rng);
    else if (path !== 'place') this.style = path;
    ({ dx: this.reachPx, dy: this.risePx } = measureReach(actor, target));
    this.flight = 0;
    if (!this.move || !this.stage) return;
    this.stage.begin(actor, target, this.move);
    if (resolvesOnArrival(this.move.move)) this.flight = this.stage.flightFrames;
  }

  /** Frames of the advance: the action resolves when they have passed. */
  get advanceFrames(): number {
    return this.move ? moveAdvanceFrames(this.move.move) + this.flight : advanceFrames(this.style);
  }

  advanceAt(t: number, opts: { rise?: boolean }): AttackFrame {
    const reach = { dx: this.reachPx, dy: this.risePx };
    if (!this.move) return advanceAt(this.style, t, reach, opts);
    this.stage?.step(moveStepAt(this.move.move, 'advance', t));
    return this.keyed(moveAdvanceAt(this.move.move, t, reach, opts));
  }

  /** The frame's key, told to the stage (none: the pose alone). */
  private keyed(f: KeyedFrame): KeyedFrame {
    this.stage?.showKey(f.key);
    return f;
  }

  /** The action was computed (the hit step starts): a move's stage learns what it damaged. Returns the frames until
   *  the action is presented: those of the steps up to the move's `resolve` step (0: now; no move: now). */
  resolved(events: readonly DamageEvent[]): number {
    if (!this.move || !this.stage) return 0;
    this.stage.resolved(events);
    return presentDelay(this.move.move);
  }

  /** The action is presented: a move draws its own effects (true); false: the caller draws the classic slash. */
  present(): boolean {
    return !!this.move && !!this.stage;
  }

  get returnFrames(): number {
    return this.move ? moveReturnFrames(this.move.move) - this.back() : RETURN_FRAMES;
  }

  /** The hero starts back (once): the stage hands over, with the frames of the later steps it has played. */
  private back(): number {
    this.played ??= this.stage?.handOver() ?? 0;
    return this.played;
  }

  returnAt(t: number): AttackFrame {
    if (!this.move) return returnAt(this.last, t, this.style);
    const u = t + this.back();
    this.stage?.step(moveStepAt(this.move.move, 'return', u));
    const f = this.keyed(moveReturnAt(this.move.move, this.last, u));
    if (f.pose === 'ready') this.stage?.ready();
    return f;
  }
}
