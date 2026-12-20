/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md D-HW38, the weapon hand rules, user rulings 2026-12-13): the grip a frame shows
 * inside an animation. Pure. The recorded grip (gen/hero_hw.yaml -> approved battle.json -> atlas) is the frame's
 * default; `weapon-motion.yaml` `weaponHands.classes.<cls>.<animation>.frames.<frame>` overrides it where the
 * animation needs another hand, layer or point (READY inside the walk, the cast's in-between `cast_gather`, a hand
 * hidden behind the body: H7, `inferred`). The Python twin the review sheets use is assets-src/gen/hero_hw_hands.py.
 * H8 (user ruling 2026-12-13, hw-weapons-v4): the layer follows the hand's screen side. The heroes are drawn in a 3/4
 * front view facing screen-left, so the lead hand (screen-left, the far side of the body) is behind the body and the
 * rear hand (screen-right, the near side) in front of it: every frame of an animation takes its weapon hand's layer
 * unless the frame names its own `z` (an exception with its `why`: the body pivots, both hands are in front, a hand is
 * drawn across the torso). READY with no animation given plays as the idle frame.
 */
import type { WeaponHand, WeaponHandsData } from '../../../types/weaponHands.js';
import { MOVE_FRAME } from '../../../types/attackMoves.js';
import { classRow } from '../../../data/classRows.js';
import { angleIndex, type Grip } from './gripPlacement.js';

/** The animation frame `frame` plays in: `anim` when that animation shows it, else the one animation that names it,
 *  else undefined (READY with no animation given: the frame's default grip applies). */
export function animationOf(h: WeaponHandsData | undefined, frame: string, anim?: string): string | undefined {
  if (!h) return undefined;
  const mv = MOVE_FRAME.exec(frame);                    // pass RA: a move's frame plays in its own animation
  if (mv) return `attack_mv_${mv[1]}`;
  if (anim !== undefined && h.animations[anim]?.includes(frame)) return anim;
  let owner: string | undefined;
  for (const [a, frames] of Object.entries(h.animations)) {
    if (!frames.includes(frame)) continue;
    if (owner !== undefined) return undefined;          // shared (READY: idle and walk): the caller must say which
    owner = a;
  }
  return owner;
}

/** H8: the layer of a hand: the lead (screen-left) hand behind the body, the rear (screen-right) hand in front. */
export function layerOfHand(hand: WeaponHand): 'front' | 'back' {
  return hand === 'lead' ? 'back' : 'front';
}

/** The animation whose weapon hand rules frame `frame`: `animationOf`, else (H8) the idle animation when it shows the
 *  frame (READY with no animation given, or READY opening a cast or an attack, plays as the idle frame). */
export function handAnimationOf(h: WeaponHandsData | undefined, frame: string, anim?: string): string | undefined {
  return animationOf(h, frame, anim) ?? (h?.animations.idle?.includes(frame) ? 'idle' : undefined);
}

/** A frame's grip in its animation. `patch`: the atlas fist patch (cut round the recorded grip's fist) belongs to
 *  this grip; false when an override moved the point (no correct patch exists for the other hand) or hid the hand. */
export interface HandGrip { grip: Grip | null; patch: boolean; anim?: string; overridden: boolean }

/** The grip of class `cls` on `frame` inside animation `anim` (resolved by `animationOf`), from the recorded grip `g`.
 *  D-HW48: the class's own `classes` row, else its `copyOf` class's (classRows.ts). */
export function handGrip(h: WeaponHandsData | undefined, cls: string, frame: string, anim: string | undefined,
  g: Grip | undefined): HandGrip {
  const a = handAnimationOf(h, frame, anim);
  const spec = a !== undefined ? classRow(h?.classes, cls)?.[a] : undefined;
  const o = spec?.frames?.[frame];
  // H8: the frame's layer is its weapon hand's unless the frame names its own (an explicit exception)
  const z = o?.z ?? (spec ? layerOfHand(spec.weaponHand) : undefined);
  if (!o) {
    if (!g || z === undefined || g.z === z) return { grip: g ?? null, patch: true, anim: a, overridden: false };
    return { grip: { ...g, z }, patch: true, anim: a, overridden: false };
  }
  // A frame with no recorded grip (a stowed key: `item`) is given one by the override's point and angle (H5).
  const base: Grip | null = g ?? (o.at && o.angle !== undefined ? { x: o.at[0], y: o.at[1], angle: o.angle, z: 'back' } : null);
  if (!base) return { grip: null, patch: false, anim: a, overridden: true };
  const out: Grip = { ...base };
  if (o.at) {
    out.x = o.at[0];
    out.y = o.at[1];
    // the recorded second fist belongs to the recorded hand
    delete out.second;
    delete out.twoHand;
  }
  if (o.angle !== undefined) {
    out.a = angleIndex({ angle: o.angle });
    out.angle = o.angle;
  }
  if (z) out.z = z;
  if (o.inferred) {
    out.inferred = true;
    out.z = 'back';                                      // H7: the hidden hand is behind the body, so is its weapon
  }
  return { grip: out, patch: !o.at && !o.inferred && !!g, anim: a, overridden: true };
}
