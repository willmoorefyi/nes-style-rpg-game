/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.2, E4): a move's projectile, the pure part: how long it flies, where it is,
 * which of the weapon's 32 angle frames points along its travel, and where it leaves from.
 */
import type { ProjectilesData } from '../../../types/attackMoves.js';
import { ANGLE_STEP, WEAPON_ANGLES, type Box } from './gripPlacement.js';

export interface Pt { x: number; y: number }

/** Frames of a flight from `from` to `to` (screen px): the distance at the data's speed, at least its `minFrames`. */
export function flightFrames(data: Pick<ProjectilesData, 'speed' | 'minFrames'>, from: Pt, to: Pt): number {
  return Math.max(data.minFrames, Math.ceil(Math.hypot(to.x - from.x, to.y - from.y) / data.speed));
}

/** The point `t` frames into a flight of `frames` (clamped to its ends). */
export function flightAt(from: Pt, to: Pt, t: number, frames: number): Pt {
  const p = frames > 0 ? Math.max(0, Math.min(1, t / frames)) : 1;
  return { x: from.x + (to.x - from.x) * p, y: from.y + (to.y - from.y) * p };
}

/** The weapon atlas angle (weapon_cut.py: frame i points i x 11.25 degrees, 0 = screen left, 90 = up) whose frame
 *  points from `from` to `to`. */
export function travelAngleIndex(from: Pt, to: Pt): number {
  const deg = (Math.atan2(from.y - to.y, from.x - to.x) * 180) / Math.PI;
  return ((Math.round(deg / ANGLE_STEP) % WEAPON_ANGLES) + WEAPON_ANGLES) % WEAPON_ANGLES;
}

/** The rotation (radians, PixiJS: clockwise on screen) of a drawn projectile whose head is at +x, flying `from` to `to`. */
export function travelRotation(from: Pt, to: Pt): number {
  return Math.atan2(to.y - from.y, to.x - from.x);
}

export const centreOf = (b: Box): Pt => ({ x: b.x + b.width / 2, y: b.y + b.height / 2 });

/** Where a projectile leaves from. No weapon records its tip, so: the weapon's own sprite leaves from the middle of
 *  the weapon's box; an arrow or a shot from the end of that box nearest the point it aims at, at its mid height; without a
 *  weapon box (bare sheet, no overlay), from the hero's box in the same way. */
export function launchPoint(ownSprite: boolean, weapon: Box | null, hero: Box, aim: Pt): Pt {
  const b = weapon ?? hero;
  const c = centreOf(b);
  if (ownSprite && weapon) return c;
  return { x: aim.x < c.x ? b.x : b.x + b.width, y: c.y };
}
