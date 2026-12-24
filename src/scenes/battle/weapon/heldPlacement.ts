/**
 * Where a hero's held weapon goes on a frame (moved out of HeroWeaponView for pass RA E6, docs/REMIX_ATTACK_PLAN.md:
 * the view sits at the 250-line guideline). Pure but for the weapon art's motion data: the frame's grip (the sheet's
 * blade hold, else the weapon hand rules) and the placement of a rotated weapon at it (a hold row, the idle hold,
 * the midpoint or carry grip, the ground rule). The rules themselves are unchanged (D-HW34 to D-HW42, HW-S, HW-F).
 */
import type { Texture } from 'pixi.js';
import type { ItemData } from '../../../types/index.js';
import type { GroundRuleData } from '../../../types/weapons.js';
import type { HeroSheetFrames } from '../../../rendering/heroSheet.js';
import { WEAPON_SCALE, type WeaponArt } from '../../../rendering/WeaponArt.js';
import { placeWeapon, type Grip, type Placement, type WeaponFrame } from './gripPlacement.js';
import { idleHoldFor, placeHeld, type HeldPose } from './idleHold.js';
import { restOnGround } from './groundRule.js';
import { midFramesCached, midGrip, midGripFor } from './midGrip.js';
import { classOfSheet } from './weaponProfiles.js';
import { animationOf, handGrip, layerOfHand } from './weaponHands.js';
import { classRow } from '../../../data/classRows.js';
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

/** Pass RA3 (plan 5.2): where the weapon is drawn. `held`: in the weapon hand, by every rule above. `float` and
 *  `mount`: at the frame's recorded grip point and angle, over the body, with no fist patch, hand rule or hold.
 *  `off` (E7): the second weapon of a dual class, at the frame's `off` grip, on that grip's layer (`offZ`: the
 *  animation's `offHand` layer instead). Pass RA-F: on a `front` off grip that says `over`, the frame's cell of the
 *  sheet's off over band (the off fist's own px) is the grip's `over` texture, which the view draws over the weapon,
 *  as a blade hold's; any other off grip has no fist patch. The off weapon is rested on the ground as the main
 *  hand's is (`placeApart`). */
export type WeaponPlace = 'held' | 'float' | 'mount' | 'off';

/** Frame `name`'s grip for a weapon drawn at `place`. */
export function placedGrip(h: Held, name: string, anim: string | undefined, place: WeaponPlace): BladeGrip<Texture> {
  if (place === 'held') return heldGrip(h, name, anim);
  const rec = h.hero.grips[name];
  const a = animationOf(h.art.motion?.weaponHands, name, anim);
  if (place !== 'off') return { grip: rec ? { ...rec, z: 'front' } : null, patch: false, anim: a, overridden: false };
  const hand = a !== undefined ? classRow(h.art.motion?.weaponHands?.classes, classOfSheet(h.hero.id))?.[a]?.offHand : undefined;
  const grip: Grip | null = rec?.off ? { ...rec.off, z: hand ? layerOfHand(hand) : rec.off.z } : null;
  const over = grip?.z === 'front' && rec?.off?.over ? h.hero.offOvers[h.hero.poses.indexOf(name)] ?? null : null;
  return { grip, patch: false, anim: a, overridden: false, ...(over ? { over } : {}) };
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
 *  the row alone (`placeHold`): no idle hold, midpoint or carry grip. `rule`: the ground rule (the view passes a
 *  taut flail's, groundRule.ts `tautRule`). */
export function placeAngled(h: Held, name: string, g: Grip, frames: readonly WeaponFrame[], anim: string | undefined,
  hold: HoldPlace | undefined, rule: GroundRuleData | undefined = h.art.motion?.groundRule): Placement | null {
  const foot = h.hero.footRow;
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

/** A weapon outside the weapon hand, at grip `g` of frame `name` (point and angle alone: no hold). RA-F, second
 *  round: the off hand's (`place: off`) is then rested on the ground by the main hand's rule (`restOnGround`, the
 *  same `groundRule`), but on a frame whose recorded grip is a `drop` (the weapons lie where they fell), as the main
 *  hand's. A floating or mounted weapon is not in a hand and keeps no ground rule. */
export function placeApart(h: Held, name: string, g: Grip, frames: readonly WeaponFrame[], place: WeaponPlace): Placement | null {
  const p = placeWeapon(g, frames, WEAPON_SCALE);
  const foot = h.hero.footRow;
  if (!p || place !== 'off' || foot === undefined || h.hero.grips[name]?.drop) return p;
  return restOnGround(p, frames, WEAPON_SCALE, foot, h.art.motion?.groundRule);
}
