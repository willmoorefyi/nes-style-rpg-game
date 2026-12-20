/**
 * Pass HW-S (the sword hold; docs/HERO_WEAPON_PLAN.md D-HW40 is the rule set it serves): where a blade is held on a
 * hero frame. Pure. A `<class>@hw` sheet may carry a `bladeHold` table (built by gen/hero_hw_atlas.py; since D-HW42
 * from the class's rod copies, as hold groups only: `families` and `frames` are then empty): per frame the grip point, the angle index and the layer of a weapon of an opted-in family
 * (`families`: sword, katana), and whether the fist is drawn over the hilt (`over`: the frame's cell of the over
 * band, the hand's own px). A hit replaces the recorded grip and the weapon hand override (weaponHands.ts) for that
 * weapon only; a sheet without the table, a family outside `families` and a frame without a row take the old path
 * unchanged. The Python twin the review sheets use is assets-src/gen/hero_hw_blade.py.
 *
 * The hold is keyed by frame, not by animation: every in-scope frame has one weapon hand across the animations that
 * show it (idle and walk share READY's hand in all 12 classes), so the live battle, which passes no animation, and a
 * caller that names one resolve the same row.
 *
 * Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" section 3): a sheet may carry several hold
 * tables, one a hold group (`groups`: haft = hammer and axe, staff, knife ...; the sword and katana table stays the
 * sheet's own `families` / `frames`). A weapon takes the table whose `families` name its family. A group's row may be
 * keyed `<frame>@<animation>` (READY inside the walk is carried, in idle planted), which wins inside that animation;
 * a row may say `plant` (upright through the fist, its foot on the ground line: idleHold.ts `placeHeld` at the row's
 * angle) and a group may give `mid` (the fist's place along the pole: midGrip.ts `midFrames`). A frame with a row is
 * placed by the row alone (`placeHold`): the family modules idleHold, midGrip and carryGrip are not consulted. A
 * group or frame without a row draws exactly as before.
 */
import type { GroundRuleData } from '../../../types/weapons.js';
import type { WeaponHandsData } from '../../../types/weaponHands.js';
import { ANGLE_STEP, WEAPON_ANGLES, placeWeapon, type Grip, type Placement, type WeaponFrame } from './gripPlacement.js';
import { restOnGround } from './groundRule.js';
import { placeHeld } from './idleHold.js';
import { midFramesCached } from './midGrip.js';
import { handAnimationOf, type HandGrip } from './weaponHands.js';

/** One frame's hold: the grip point (native px in the cell), the 32-angle index, the layer, the fist over the hilt.
 *  HW-F: `plant`: the weapon stands upright through the point, slid along its axis until its foot is on the ground.
 *  D-HW42 (a class imported with per-type rod copies): `mid`: this row's own fist place along the weapon, which wins
 *  over its table's (a staff drawn held at the butt on one key, mid-shaft on another). */
export interface BladeHoldRow { x: number; y: number; a: number; z: 'front' | 'back'; over?: boolean; plant?: boolean; mid?: number }

/** HW-F: how a table's rows are placed: `mid`, the fist's place along the weapon from its foot (0.5: a pole held at
 *  its middle; missing: the art's own grip point); `minHead`, the px of weapon a `plant` row needs above the fist. */
export interface HoldPlace { plant?: boolean; mid?: number; minHead?: number }

/** HW-F: the hold table of one more hold group of the sheet (its families, rows and placement parameters). */
export interface BladeHoldGroup extends HoldPlace { name: string; families: string[]; frames: Record<string, BladeHoldRow> }

/** A sheet's hold table. `overRow`: the first band row of the over band (missing when no row draws one).
 *  HW-F: `groups`: the tables of the other hold groups (missing: the sword table alone). */
export interface BladeHold {
  families: string[]; overRow?: number; frames: Record<string, BladeHoldRow>; groups?: BladeHoldGroup[];
}

/** Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1 "Hold group"): the hold group a class with attack moves falls back to: a
 *  family with no table on the sheet takes the table named `group`; with `only` (the class's fallback move) every
 *  family does. */
export interface HoldVia { group: string; only?: boolean }

/** HW-F: the table of the sheet that holds a weapon of `family`: the sheet's own (sword, katana) or a group's.
 *  Pass RA: `via`, the fallback group of a class with attack moves (a sheet without that group: the family's own). */
export function holdTableFor(hold: BladeHold | undefined, family: string | undefined, via?: HoldVia):
  (Pick<BladeHold, 'families' | 'frames'> & HoldPlace) | null {
  if (!hold || family === undefined) return null;
  const named = via ? hold.groups?.find((g) => g.name === via.group) ?? null : null;
  if (named && via?.only) return named;
  if (hold.families.includes(family)) return hold;
  return hold.groups?.find((g) => g.families.includes(family)) ?? named;
}

/** The sheet's hold row of `frame` for a weapon of `family`; null when the sheet has no table, the family is not
 *  opted in or the frame has no row (the recorded grip and the weapon hand rules apply).
 *  HW-F: inside animation `anim` a row keyed `<frame>@<anim>` wins over the frame's own. */
export function bladeHoldFor(hold: BladeHold | undefined, family: string | undefined, frame: string,
  anim?: string, via?: HoldVia): BladeHoldRow | null {
  const table = holdTableFor(hold, family, via);
  if (!table) return null;
  // an own key only: a frame name must never resolve to something on Object.prototype
  const own = (k: string): BladeHoldRow | null => (Object.prototype.hasOwnProperty.call(table.frames, k) ? table.frames[k] : null);
  return (anim !== undefined ? own(`${frame}@${anim}`) : null) ?? own(frame);
}

/** HW-F: the frames with a cell in the over band: every frame one of the sheet's tables draws the fist over (a row
 *  keyed `<frame>@<animation>` is its frame's: the cell is the hand's own px, whatever the weapon and animation). */
export function overFrames(hold: BladeHold | undefined): Set<string> {
  const out = new Set<string>();
  for (const t of hold ? [hold, ...(hold.groups ?? [])] : []) {
    for (const [k, r] of Object.entries(t.frames)) if (r.over) out.add(k.split('@')[0]);
  }
  return out;
}

/** A hold row as a grip: the angle is the index's, so it is always on the 32-angle grid. */
export function holdGrip(row: BladeHoldRow): Grip {
  const a = ((row.a % WEAPON_ANGLES) + WEAPON_ANGLES) % WEAPON_ANGLES;
  return { x: row.x, y: row.y, a, angle: a * ANGLE_STEP, z: row.z };
}

/** A frame's grip with what is drawn over the weapon. `over` undefined: no hold applied (the fist band's patch rules
 *  of weaponHands.ts stand); else the hold's over texture, or null when it draws none.
 *  HW-F: `hold`: how a group's row is placed (`placeHold`); missing on the plain placement (the sword table: the
 *  art's own grip point on the row's point) and when no hold applied (`holdOf` tells the two apart by `over`). */
export interface BladeGrip<T> extends HandGrip { over?: T | null; hold?: HoldPlace }

/** HW-F: how the grip's hold row is placed, or undefined when no hold applied (the family modules place it). */
export function holdOf<T>(g: BladeGrip<T>): HoldPlace | undefined {
  return g.over === undefined ? undefined : g.hold ?? {};
}

/** The parts of a sliced sheet the hold reads (rendering/heroSheet.ts `HeroSheetFrames`). */
export interface BladeHoldSheet<T> { poses: string[]; bladeHold?: BladeHold; overs?: readonly (T | null)[] }

/**
 * The hold's grip of `frame` for a weapon of `family`, or null (no hold: the caller takes `handGrip`).
 * `patch` is false: the fist band's patch is cut round the recorded grip and angle, never the hold's.
 * `over` is the frame's over texture on a `front` hold only. A `back` hold draws none: the weapon is already under
 * the whole body there, so the fist covers the hilt by itself, and a second copy of the fist px would only be drawn
 * twice (denser than the body while it fades, see HeroWeaponView.follow).
 * `anim` is resolved as `handGrip` resolves it, so the view's other per-animation rules read the same animation.
 * HW-F: that animation also picks a `<frame>@<animation>` row; `hold` carries the row's `plant` and its table's
 * `mid` and `minHead` for `placeHold` (read it through `holdOf`).
 */
export function bladeGrip<T>(sheet: BladeHoldSheet<T>, family: string | undefined, frame: string,
  hands: WeaponHandsData | undefined, anim: string | undefined, via?: HoldVia): BladeGrip<T> | null {
  const a = handAnimationOf(hands, frame, anim);
  const row = bladeHoldFor(sheet.bladeHold, family, frame, a, via);
  if (!row) return null;
  const table = holdTableFor(sheet.bladeHold, family, via);
  const over = row.over && row.z === 'front' ? sheet.overs?.[sheet.poses.indexOf(frame)] ?? null : null;
  const hold: HoldPlace = { ...(row.plant ? { plant: true } : {}),
    ...(row.mid !== undefined ? { mid: row.mid } : table?.mid !== undefined ? { mid: table.mid } : {}),
    ...(table?.minHead !== undefined ? { minHead: table.minHead } : {}) };
  // the sword table's rows have none of the three: their grip is exactly the sword pass's (no `hold` key)
  return { grip: holdGrip(row), patch: false, over, anim: a, overridden: true, ...(Object.keys(hold).length ? { hold } : {}) };
}

/**
 * HW-F: where a held weapon goes (body local px), from its hold row's grip `g` alone: the placement that replaces
 * idleHold, midGrip and carryGrip for a frame with a row, reusing their mechanisms.
 * A `plant` row stands the weapon upright at the row's angle through the point, its foot on the ground line
 * (`placeHeld`; `minHead` px of it above the fist, else it is drawn at its own grip, as the idle hold does). Every
 * other row places the weapon at the point: with `mid`, the frames whose grip point is moved to that fraction of the
 * weapon's length (`midFrames`), else the art's own grip point. A placement that is not planted is then rested on
 * the ground (groundRule.ts). With no `plant` and no `mid` (the sword
 * table) this is the placement a blade hold always had. The Python twin is hero_hw_poses.HoldAtlas.placement.
 */
export function placeHold(g: Grip, h: HoldPlace, frames: readonly WeaponFrame[], scale: number,
  footRow: number | undefined, rule: GroundRuleData | undefined): Placement | null {
  const held = h.plant && footRow !== undefined
    ? placeHeld(g, { angle: g.angle, dx: 0, minHead: h.minHead ?? 0 }, frames, scale, footRow) : null;
  if (held?.planted) return held;
  const moved = !held && h.mid !== undefined ? midFramesCached(frames, h.mid) : frames;
  const p = held ?? placeWeapon(g, moved, scale);
  if (!p || footRow === undefined) return p;
  return restOnGround(p, moved, scale, footRow, rule);
}
