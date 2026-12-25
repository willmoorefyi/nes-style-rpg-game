/**
 * RA-I-222 (docs/REMIX_ATTACK_OPEN_ISSUES.md; docs/REMIX_GEAR_PLAN.md 14.6): a chain weapon with a head (a flail) on
 * a move's keys. Pure but for the held weapon's motion data. The taut whole sprite (the art's `drawn` set) shows on the move's hit key only; on every other
 * key and bridge the handle follows the hand and the head swings on its link: it trails the handle's turn since the
 * frame before (in play order; READY before the first), pulled down a little by its weight, and never passes the
 * floor. A handle that has hardly turned lets the head hang (twoStick.ts `twoStickLayout`, as at rest).
 * A frame of `swing.heads` (class, frame: angle index) has its head's direction hand-set instead: where the trailing
 * head would lie lost over the body (the plague doctor's censer_swing key 1: it hangs between the legs).
 * Follow-up (factory bead tf-9cb): the off hand's flail of a dual move (`place: off`) swings the same way at the off
 * grip, and each hand is taut on its own hit key only (the move's effect with that `hand`).
 * Data: weapon-motion.yaml `twoStick.swing`. Native px of the hero's cell, 32-angle indices (0 = screen-left, 8 = up).
 */
import { MOVE_FRAME, moveFrames, type AttackMove } from '../../../types/attackMoves.js';
import type { TwoStickData, WeaponMotionData } from '../../../types/weapons.js';
import { hitStep, moveKeyCount } from '../../../data/attackMoves.js';
import { ANGLE_STEP, WEAPON_ANGLES, angleIndex, type Grip } from './gripPlacement.js';
import { stickDir, twoStickLayout, type StickArt, type TwoStickLayout } from './twoStick.js';
import { placedGrip, type Held, type WeaponPlace } from './heldPlacement.js';
import { classOfSheet } from './weaponProfiles.js';

const HALF = WEAPON_ANGLES / 2;
const wrap = (a: number): number => ((a % WEAPON_ANGLES) + WEAPON_ANGLES) % WEAPON_ANGLES;

/** The key a hand's weapon is taut on: the key of the step of the move's effect with that `hand`, else of the
 *  move's hit step (a move whose effects name no hand, or not this one). */
export function tautKey(move: AttackMove, hand: 'main' | 'off' = 'main'): number {
  const own = move.effects.find((e) => e.hand === hand)?.step;
  const step = typeof own === 'number' ? Math.max(1, Math.min(move.sequence.length, own)) : hitStep(move);
  return move.sequence[step - 1].key;
}

/** The frame shown before swing frame `frame` of class `cls` (READY before the move's first), or null: `frame` is
 *  no move frame of the class, or it is the hit key of `hand` (the weapon is taut there). */
export function swingFrom(motion: Pick<WeaponMotionData, 'attackMoves'> | null | undefined, cls: string, frame: string,
  hand: 'main' | 'off' = 'main'): string | null {
  const m = MOVE_FRAME.exec(frame);
  const moves = motion?.attackMoves;
  const row = moves && Object.prototype.hasOwnProperty.call(moves, cls) ? moves[cls] : undefined;
  const move: AttackMove | undefined = m && row && Object.prototype.hasOwnProperty.call(row.moves, m[1]) ? row.moves[m[1]] : undefined;
  if (!m || !move) return null;
  if (m[2] === 'k' && Number(m[3]) === tautKey(move, hand)) return null;
  const order = moveFrames(m[1], moveKeyCount(move));
  const i = order.indexOf(frame);
  return i < 0 ? null : i === 0 ? 'ready' : order[i - 1];
}

/** How far the handle turned from angle index `from` to `to`, by the short way (-16 to 15 steps). */
export function turnOf(from: number, to: number): number {
  return wrap(to - from + HALF) - HALF;
}

/** The angle index nearest to the way vector (x, y) points (y grows down). */
function indexOf(x: number, y: number): number {
  return wrap(Math.round((Math.atan2(-y, -x) * 180) / Math.PI / ANGLE_STEP));
}

/** The hand-set way the head points from the handle's tip on `frame` of class `cls` (`swing.heads`), or undefined. */
export function headSet(cfg: TwoStickData, cls: string, frame: string): number | undefined {
  const heads = cfg.swing?.heads;
  const row = heads && Object.prototype.hasOwnProperty.call(heads, cls) ? heads[cls] : undefined;
  return row && Object.prototype.hasOwnProperty.call(row, frame) ? wrap(row[frame]) : undefined;
}

/** The handle, links and swung head at grip `g`, the handle having been at `before` on the frame before; null when
 *  it has turned less than `swing.minTurn` steps (the head hangs) or the data has no `swing`. `floor`: the ground line.
 *  `head`: the frame's hand-set direction (`headSet`), which replaces the trailing one, whatever the turn. */
export function chainSwingLayout(cfg: TwoStickData, g: Grip, before: Pick<Grip, 'angle' | 'a'>, stick: StickArt,
  floor: number | undefined, head?: number): TwoStickLayout | null {
  const sw = cfg.swing;
  const a = angleIndex(g);
  const turn = turnOf(angleIndex(before), a);
  if (!sw || (head === undefined && Math.abs(turn) < sw.minTurn)) return null;
  const [hx, hy] = stickDir(a);
  const tip: [number, number] = [g.x + hx * stick.reach, g.y + hy * stick.reach];
  // the head points the way the handle's chain end (its tip, or its butt for a negative reach) did `lag` steps ago,
  // and sags by its weight
  const [tx, ty] = stickDir(a - Math.sign(turn) * sw.lag + (stick.reach < 0 ? HALF : 0));
  let d = head ?? indexOf(tx, ty + sw.sag);
  const length = sw.chain + (stick.head?.length ?? stick.length);
  // past the floor: toward level, on the side it already leans (a head straight down goes forward, screen-left)
  const level = stickDir(d)[0] > 0 ? HALF : 0;
  for (let i = 0; i < HALF && floor !== undefined && d !== level && tip[1] + stickDir(d)[1] * length > floor; i++) d = wrap(d + Math.sign(turnOf(d, level)));
  const [dx, dy] = stickDir(d);
  const end: [number, number] = [tip[0] + dx * sw.chain, tip[1] + dy * sw.chain];
  const n = Math.max(1, Math.round(sw.chain / cfg.step));
  const links: [number, number][] = [];
  for (let i = 1; i < n; i++) links.push([tip[0] + ((end[0] - tip[0]) * i) / n, tip[1] + ((end[1] - tip[1]) * i) / n]);
  // the head's chain end points back at the handle's tip
  return { held: { x: g.x, y: g.y, a, angle: a * ANGLE_STEP, z: g.z }, links, linkZ: g.z, second: { a: wrap(d + HALF), end, z: g.z }, tuck: false };
}

/** The hand a weapon drawn at `place` is in (its own hit key is the taut one). */
export const handOf = (place: WeaponPlace): 'main' | 'off' => (place === 'off' ? 'off' : 'main');

/** The pieces of the chain weapon `h` holds at `place` on frame `name` (grip `g`, animation `anim`): swung on a
 *  move's frame when it has a head, else hanging or tucked (twoStick.ts). The off hand never tucks (the tuck rows
 *  are the main hand's points), nor does a weapon with a head (a ninja's kusarigama: its weight hangs). */
export function chainLayout(h: Held, place: WeaponPlace, anim: string | undefined, cfg: TwoStickData, name: string, g: Grip,
  stick: StickArt, floor: number | undefined): TwoStickLayout {
  const cls = classOfSheet(h.hero.id);
  const from = stick.head ? swingFrom(h.art.motion, cls, name, handOf(place)) : null;
  const before = from ? placedGrip(h, from, anim, place).grip : null;
  // a weapon with a head never tucks either: the tuck lays a nunchaku's second stick behind the body
  const rest = place === 'off' || stick.head ? { ...cfg, tuck: undefined } : cfg;
  return (before ? chainSwingLayout(cfg, g, before, stick, floor, headSet(cfg, cls, name)) : null) ?? twoStickLayout(rest, cls, name, g, stick, floor);
}
