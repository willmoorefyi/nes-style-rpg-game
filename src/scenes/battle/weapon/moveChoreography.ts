/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1, E3): a move's timeline in battle. Pure.
 * The hero reaches the enemy on the move's `path` (the attack choreography's lunge, dash or leap; `place`: it stays in
 * line). The sequence's steps before the hit step end as the hero arrives: the advance lasts the path's own frames,
 * or the steps' when they are longer, and shows the bridge-in pose until the first step starts. The action resolves
 * as the hit step starts (`hitStep`); that key holds while the result is shown; the steps after it play at the
 * contact point before the hero goes back. Each key is named by a choreography pose, so the party view maps it onto
 * the move's drawn keys, or, on a sheet without them, onto the family's profile keys down to the core attack key
 * (profileChoreography.ts `profileFrame`): key 1 `atk_wind2`, key 2 `attack`, key 3 `atk_follow`, the bridge-in
 * `atk_wind1`.
 * Pass RA-F (moves of up to six keys): a frame that shows a step also names its `key`, and the party view shows that
 * key's own frame by name (`mv_<id>_k<key>`) on a sheet that carries the move; the pose is what a sheet without the
 * keys shows (keys 4 to 6 as a second strike and its follow). The action is computed as the hit step starts and
 * presented `presentDelay` frames later, as the move's `resolve` step starts (`resolveStep`).
 */
import type { BattlePose } from '../../../rendering/CharacterAtlas.js';
import type { AttackMove, MoveKey, MoveStep } from '../../../types/attackMoves.js';
import { hitStep, resolveStep } from '../../../data/attackMoves.js';
import { advanceAt, advanceFrames, returnAt, RETURN_FRAMES, type AttackFrame, type AttackReach } from '../attackChoreography.js';

const KEY_POSE: Record<MoveKey, BattlePose> = { 1: 'atk_wind2', 2: 'attack', 3: 'atk_follow', 4: 'attack', 5: 'atk_follow', 6: 'atk_follow' };
export const BRIDGE_IN_POSE: BattlePose = 'atk_wind1';

/** The choreography pose that stands for a move's key. */
export function keyPose(key: MoveKey): BattlePose {
  return KEY_POSE[key];
}

/** A frame of a move's timeline: `key` is the move's key it shows (none: a bridge, the path's return, READY). */
export interface KeyedFrame extends AttackFrame { key?: MoveKey }
const keyed = (dx: number, dy: number, key: MoveKey): KeyedFrame => ({ dx, dy, pose: keyPose(key), key });

const total = (steps: readonly MoveStep[]): number => steps.reduce((n, s) => n + s.frames, 0);

/** The step shown `t` frames into `steps` (the last one from their end on); undefined for no steps. */
function stepAt(steps: readonly MoveStep[], t: number): MoveStep | undefined {
  let u = t;
  for (const s of steps) {
    if (u < s.frames) return s;
    u -= s.frames;
  }
  return steps[steps.length - 1];
}

export interface MoveParts { pre: MoveStep[]; hit: MoveStep; post: MoveStep[] }

/** The sequence split at the step the action resolves on. */
export function moveParts(move: AttackMove): MoveParts {
  const h = hitStep(move);
  return { pre: move.sequence.slice(0, h - 1), hit: move.sequence[h - 1], post: move.sequence.slice(h) };
}

/** Frames from the start of the advance to the frame the action resolves on. */
export function moveAdvanceFrames(move: AttackMove): number {
  const run = move.path === 'place' ? 0 : advanceFrames(move.path);
  return Math.max(run, total(moveParts(move).pre));
}

/** Pose and offset `t` frames into a move's advance (from its end on: the hit key at the contact point). */
export function moveAdvanceAt(move: AttackMove, t: number, reach: number | AttackReach, opts: { rise?: boolean } = {}): KeyedFrame {
  const { pre, hit } = moveParts(move);
  const dur = moveAdvanceFrames(move);
  const lead = dur - total(pre);
  const key = t >= dur ? hit.key : t < lead ? undefined : stepAt(pre, t - lead)!.key;
  const at = (dx: number, dy: number): KeyedFrame => (key === undefined ? { dx, dy, pose: BRIDGE_IN_POSE } : keyed(dx, dy, key));
  if (move.path === 'place') return at(0, 0);
  const run = advanceFrames(move.path);
  const f = advanceAt(move.path, dur > 0 ? Math.min(t, dur) * run / dur : run, reach, opts);
  return at(f.dx, f.dy);
}

/** The sequence step (1-based) that has started `t` frames into the advance (`return`: `t` frames after the
 *  result): 0 before the first step; the hit step from the advance's end on; the last step once the steps after the
 *  hit have played. */
export function moveStepAt(move: AttackMove, phase: 'advance' | 'return', t: number): number {
  const { pre, post } = moveParts(move);
  const count = (steps: readonly MoveStep[], u: number): number => {
    let n = 0;
    for (let at = 0; n < steps.length && u >= at; n++) at += steps[n].frames;
    return n;
  };
  if (phase === 'return') return pre.length + 1 + (t >= total(post) ? post.length : Math.max(0, count(post, t)));
  const dur = moveAdvanceFrames(move);
  const lead = dur - total(pre);
  return t >= dur ? pre.length + 1 : t < lead ? 0 : count(pre, t - lead);
}

/** Frames of the steps after the hit that have played `since` frames after the action resolved: the hit step shows
 *  its own frames first, then each later step its own (pass RA3: they play while the result is shown). */
export function movePostPlayed(move: AttackMove, since: number): number {
  const { hit, post } = moveParts(move);
  return Math.max(0, Math.min(total(post), since - hit.frames));
}

/** Pass RA-F: frames from the action's computation (the hit step starts) to its presentation (the move's `resolve`
 *  step starts): the frames of the steps between them; 0 without a later `resolve`. */
export function presentDelay(move: AttackMove): number {
  return total(move.sequence.slice(hitStep(move) - 1, resolveStep(move) - 1));
}

/** Frames of the way back: the steps after the hit at the contact point, then the return. */
export function moveReturnFrames(move: AttackMove): number {
  return total(moveParts(move).post) + RETURN_FRAMES;
}

/** Pose and offset `t` frames after the result: the steps after the hit where the hero stands (`from`), then the
 *  path's return to the line (`place`: the last key, then READY, without moving). The return's follow-through pose
 *  shows the move's last key when that is beyond key 3 (a three-key move: `atk_follow`, its key 3, as ever). */
export function moveReturnAt(move: AttackMove, from: AttackFrame, t: number): KeyedFrame {
  const { post } = moveParts(move);
  const hold = total(post);
  if (t < hold) return keyed(from.dx, from.dy, stepAt(post, t)!.key);
  const f: AttackFrame = move.path !== 'place' ? returnAt(from, t - hold, move.path)
    : { dx: 0, dy: 0, pose: (t - hold) / RETURN_FRAMES < 0.3 ? 'atk_follow' : 'ready' };
  const last = move.sequence[move.sequence.length - 1].key;
  return f.pose === 'atk_follow' && last > 3 ? { ...f, key: last } : f;
}
