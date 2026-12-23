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
  /** D-HW38 H7: the weapon hand is hidden behind the body and this point was inferred (always `back`, no fist patch). */
  inferred?: boolean;
  /** Pass RA E7 (`place: dual`): the OFF hand's grip on this frame, the second weapon's (`second` above is the second
   *  fist of a two-handed hold of the ONE weapon, a different thing). Written by the importer for a dual class. */
  off?: OffGrip;
}

/** The off hand's grip (cell native px; `angle` degrees, 0 = screen-left; `a` its 32-angle index when recorded; `z`
 *  the layer of the off-hand weapon, over or under the body). Pass RA-F, `over`: the sheet's off over band has this
 *  frame's cell, the off fist's own px, drawn over a `front` off-hand weapon (rendering/heroSheet.ts `offOverRow`). */
export interface OffGrip { x: number; y: number; angle: number; a?: number; z: 'front' | 'back'; over?: boolean }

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

/** Plan 2.5: the nunchaku's drawn frames, placed at the grip by name, never rotated. */
export const NUNCHAKU_FRAMES = ['rest', 'wind', 'whirl_a', 'whirl_b', 'snap'] as const;
export type NamedFrame = typeof NUNCHAKU_FRAMES[number];
/** The whirl alternates its two frames this often (render frames). */
export const WHIRL_STEP = 3;

/** The named weapon frame hero frame `name` shows, `tick` render frames into it. */
export function namedFrame(name: string, tick = 0): NamedFrame {
  switch (name) {
    case 'flail_wind': return 'wind';                 // flail_b1 leaves READY: it shows rest (P2 review)
    case 'flail_whirl': return Math.floor(tick / WHIRL_STEP) % 2 ? 'whirl_b' : 'whirl_a';
    case 'flail_snap': case 'flail_b2': case 'flail_b3': return 'snap';
    default: return 'rest';
  }
}

/** Pass RW: a hero frame of a weapon profile's attack (its keys and bridges, the core attack keys). */
export function profileStrikeFrame(name: string): boolean {
  return /^(slash|heavy|thrust|punch|bow|gun|atk)_|^attack$/.test(name);
}
/** Pass RW: any attack frame: a profile's, or a move's own key or bridge (`mv_<id>_k1`). */
export function strikeFrame(name: string): boolean {
  return profileStrikeFrame(name) || name.startsWith('mv_');
}

/** Pass RA E8: the named weapon frame a move's `overlay: named` step shows (`whirl` alternates as the flail key does). */
export function namedStepFrame(frame: 'rest' | 'wind' | 'whirl' | 'snap', tick = 0): NamedFrame {
  return frame === 'whirl' ? (Math.floor(tick / WHIRL_STEP) % 2 ? 'whirl_b' : 'whirl_a') : frame;
}

/** A named frame at the grip (no angle: `index` is -1). */
export function placeNamed(g: Grip, f: WeaponFrame, scale: number): Placement {
  const [, , w, h, gx, gy] = f;
  const x = (g.x - gx) * scale;
  const y = (g.y - gy) * scale;
  return { index: -1, x, y, z: g.z, box: { x, y, width: w * scale, height: h * scale } };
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
