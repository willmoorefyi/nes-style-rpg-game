/**
 * A hero's attack move inside a Remix action's stage time (pass RA's moves, docs/REMIX_ATTACK_PLAN.md; open issue
 * RA-I-117). The classic battle plays a move on its own clock: the advance, the result's hold on the hit key, the
 * steps after the hit, the way back (partyAttackTimeline.ts). The Remix stage gives an action a fixed time, so the
 * move is laid over it: the advance, the hit step (which takes whatever time is to spare), the later steps and the
 * return; a move longer than the stage's time plays faster by the ratio, never cut. The action is presented as the
 * move's `resolve` step starts (the hit step when it names none).
 */
import type { Container } from 'pixi.js';
import type { DamageEvent } from '../../../battle/BattleStateMachine.js';
import type { ResolvedMove } from '../../../data/attackMoves.js';
import type { AttackFrame } from '../attackChoreography.js';
import { PartyAttackTimeline } from '../partyAttackTimeline.js';
import { moveParts, moveReturnFrames } from '../weapon/moveChoreography.js';
import type { MoveStage } from '../weapon/moveStage.js';

export class RemixMovePlayer {
  private readonly timeline = new PartyAttackTimeline();
  /** Move frames of the advance, of the hold on the hit step, and move frames a stage frame plays (1 or more). */
  private advance = 0;
  private hold = 0;
  private rate = 1;
  private hitFrames = 0;
  private struck = false;

  constructor(stage: MoveStage | null) {
    this.timeline.stage = stage;
  }

  /** True while a move is on stage. */
  get playing(): boolean { return this.timeline.move !== null; }
  /** Move frames a stage frame plays (tests). */
  get speed(): number { return this.rate; }

  /** A Fight of `total` stage frames starts. False: no move plays (`?attack=`), the caller keeps its own motion. */
  begin(actor: Container, target: Container | null, move: ResolvedMove, total: number): boolean {
    this.end();
    this.timeline.begin(actor, target, move);
    const m = this.timeline.move?.move;
    if (!m) return false;
    this.advance = this.timeline.advanceFrames;
    this.hitFrames = moveParts(m).hit.frames;
    const length = this.advance + this.hitFrames + moveReturnFrames(m);
    this.rate = Math.max(1, length / Math.max(1, total));
    this.hold = this.hitFrames + Math.max(0, total - length);
    this.struck = false;
    return true;
  }

  /** The hero's frame `t` stage frames in. `strike` is called once, as the hit step starts. */
  at(t: number, opts: { rise?: boolean }, strike: () => void): { frame: AttackFrame; arrived: boolean } {
    const u = t * this.rate;
    if (u < this.advance) return { frame: this.timeline.advanceAt(u, opts), arrived: false };
    if (!this.struck) {
      this.struck = true;
      this.timeline.last = this.timeline.advanceAt(this.advance, opts);
      strike();
    }
    const since = u - this.advance;
    if (since < this.hold) return { frame: this.timeline.advanceAt(this.advance, opts), arrived: true };
    return { frame: this.timeline.returnAt(since - this.hold), arrived: true };
  }

  /** The action's events, told as the hit step starts: the move's effects land on what it damaged. Returns the stage
   *  frames until the action is presented. */
  resolved(events: readonly DamageEvent[]): number {
    const wait = this.timeline.resolved(events);
    // the stage keeps the clock here: the timeline takes the later steps over at once (its stage plays none itself)
    void this.timeline.returnFrames;
    return wait <= 0 ? 0 : (this.hold + wait - this.hitFrames) / this.rate;
  }

  /** The action is over: nothing of the move is left on screen. */
  end(): void {
    this.timeline.reset();
  }
}
