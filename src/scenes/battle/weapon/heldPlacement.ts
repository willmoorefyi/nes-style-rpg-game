/**
 * Where a hero's held weapon goes on a frame (moved out of HeroWeaponView for pass RA E6, docs/REMIX_ATTACK_PLAN.md:
 * the view sits at the 250-line guideline). Pure but for the weapon art's motion data: the frame's grip (the sheet's
 * blade hold, else the weapon hand rules) and the placement of a rotated weapon at it (a hold row, the idle hold,
 * the midpoint or carry grip, the ground rule). The rules themselves are unchanged (D-HW34 to D-HW42, HW-S, HW-F).
 */
import type { Texture } from 'pixi.js';
import type { ItemData } from '../../../types/index.js';
import type { HeroSheetFrames } from '../../../rendering/heroSheet.js';
import { WEAPON_SCALE, type WeaponArt } from '../../../rendering/WeaponArt.js';
import { placeWeapon, type Grip, type Placement, type WeaponFrame } from './gripPlacement.js';
import { idleHoldFor, placeHeld, type HeldPose } from './idleHold.js';
import { restOnGround } from './groundRule.js';
import { midFramesCached, midGrip, midGripFor } from './midGrip.js';
import { classOfSheet } from './weaponProfiles.js';
import { handGrip } from './weaponHands.js';
import { carryGripFor } from './carryGrip.js';
import { bladeGrip, placeHold, type BladeGrip, type HoldPlace, type HoldVia } from './bladeHold.js';

/** What is held and how: the sheet, the weapon art, the item, and (pass RA) the fallback hold group of a class with moves. */
export interface Held { hero: HeroSheetFrames; art: WeaponArt; item: ItemData | null; via?: HoldVia }

/** D-HW38: frame `name`'s grip inside animation `anim` (weaponHands.ts), from the atlas's recorded grip.
 *  HW-S: the sheet's blade hold first (bladeHold.ts), for a weapon of an opted-in family on a frame with a row. */
export function heldGrip(h: Held, name: string, anim: string | undefined): BladeGrip<Texture> {
  const hands = h.art.motion?.weaponHands;
  return bladeGrip(h.hero, h.item?.family, name, hands, anim, h.via)
    ?? handGrip(hands, classOfSheet(h.hero.id), name, anim, h.hero.grips[name]);
}

/** The hold (D-HW34) of frame `name` with the held weapon in animation `anim`, or null; none without the sheet's soles row. */
export function heldIdle(h: Held, name: string, anim: string | undefined): HeldPose | null {
  if (h.hero.footRow === undefined) return null;
  return idleHoldFor(h.art.motion?.idleHold, classOfSheet(h.hero.id), name, h.item?.family, anim);
}

/** A rotated weapon (its angle `frames`) at frame `name`: upright and planted on a standing-hold frame (D-HW34), else
 *  at its grip. D-HW36: every placement but a planted hold and a `drop` grip is then rested on the ground.
 *  D-HW37: a staff with no hold on this frame (and no `drop` grip) is held at its midpoint, or (D-HW39) carried near
 *  the head; the ground rule then reads the same moved frames. HW-F: a frame with a hold row (`hold`) is placed by
 *  the row alone (`placeHold`): no idle hold, midpoint or carry grip. */
export function placeAngled(h: Held, name: string, g: Grip, frames: readonly WeaponFrame[], anim: string | undefined,
  hold: HoldPlace | undefined): Placement | null {
  const foot = h.hero.footRow;
  const rule = h.art.motion?.groundRule;
  if (hold) return placeHold(g, hold, frames, WEAPON_SCALE, foot, rule);
  const idle = heldIdle(h, name, anim);
  const held = idle && foot !== undefined ? placeHeld(g, idle, frames, WEAPON_SCALE, foot) : null;
  if (held?.planted) return held;
  const cls = classOfSheet(h.hero.id);
  const mid = !held && !g.drop ? midGripFor(h.art.motion?.midGrip, cls, name, h.item?.family, anim)
    ?? carryGripFor(h.art.motion?.carryGrip, cls, name, h.item?.family, anim) : null;
  const moved = mid ? midFramesCached(frames, mid.fraction) : frames;
  const p = held ?? placeWeapon(mid ? midGrip(g, mid) : g, moved, WEAPON_SCALE);
  if (!p || foot === undefined || g.drop) return p;
  return restOnGround(p, moved, WEAPON_SCALE, foot, rule);
}
