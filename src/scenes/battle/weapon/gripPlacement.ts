/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.4, 2.5, 2.9): where the weapon sprite goes for a frame's grip. Pure.
 * Inputs in native px (the grip inside the 80 x 80 cell, the weapon frame's rect and its grip point); outputs in the
 * body sprite's local px (`scale` texture px per native px, 2 for every battle sheet).
 */
export const WEAPON_ANGLES = 32;
export const ANGLE_STEP = 360 / WEAPON_ANGLES;

export interface Grip {
  x: number; y: number; angle: number; a?: number; z: 'front' | 'back'; hand?: 'n' | 'f';
  twoHand?: boolean; second?: [number, number]; guided?: boolean; drop?: boolean;
}

/** [x, y, w, h, gx, gy]: a weapon frame's rect on its page and the hand's point inside it (native px). */
export type WeaponFrame = [number, number, number, number, number, number];

/** The 32-angle index of a grip (its recorded `a`, else its angle snapped to the grid). */
export function angleIndex(g: Pick<Grip, 'angle' | 'a'>): number {
  if (g.a !== undefined && Number.isInteger(g.a)) return ((g.a % WEAPON_ANGLES) + WEAPON_ANGLES) % WEAPON_ANGLES;
  return ((Math.round(g.angle / ANGLE_STEP) % WEAPON_ANGLES) + WEAPON_ANGLES) % WEAPON_ANGLES;
}

export interface Box { x: number; y: number; width: number; height: number }

export interface Placement {
  index: number;
  /** The weapon sprite's top-left in the body's local px. */
  x: number; y: number;
  z: 'front' | 'back';
  /** The weapon's box in the body's local px (the same as x, y and the frame's size). */
  box: Box;
}

export function placeWeapon(g: Grip, frames: readonly WeaponFrame[], scale: number): Placement | null {
  const index = angleIndex(g);
  const f = frames[index];
  if (!f) return null;
  const [, , w, h, gx, gy] = f;
  const x = (g.x - gx) * scale;
  const y = (g.y - gy) * scale;
  return { index, x, y, z: g.z, box: { x, y, width: w * scale, height: h * scale } };
}

/** The union of two boxes. */
export function unionBox(a: Box, b: Box): Box {
  const x = Math.min(a.x, b.x);
  const y = Math.min(a.y, b.y);
  return { x, y, width: Math.max(a.x + a.width, b.x + b.width) - x, height: Math.max(a.y + a.height, b.y + b.height) - y };
}

/** A flat placeholder bar along the grip (weapons-ai.json failed to load): its centre line, native px. */
export function placeholderBar(g: Grip, length = 24): [number, number, number, number] {
  const r = (g.angle * Math.PI) / 180;
  return [g.x, g.y, g.x - Math.cos(r) * length, g.y - Math.sin(r) * length];
}
