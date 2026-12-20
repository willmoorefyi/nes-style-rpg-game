/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md D-HW38, the weapon hand rules H1-H7, user rulings 2026-12-13): which hand holds
 * the weapon in each animation of a hero, the layer that hand is drawn on, and the per-animation grip overrides.
 * `weapon-motion.yaml` `weaponHands`, validated by src/core/schemaValidationWeaponHands.ts and read by
 * src/scenes/battle/weapon/weaponHands.ts (twin: assets-src/gen/hero_hw_hands.py).
 */

/** The hand that holds the weapon: `lead` (the enemy side of the stance, further screen-left at rest) or `rear`. */
export type WeaponHand = 'lead' | 'rear';

/** A grip override of one frame inside one animation (cell native px; angle in degrees, 0 = screen-left). */
export interface HandFrameOverride {
  /** The weapon fist's point instead of the frame's recorded grip (another hand, or a corrected fist). */
  at?: [number, number];
  /** The weapon's angle on this frame in this animation (every weapon; a staff's `midGrip` angle still wins). */
  angle?: number;
  /** The weapon hand's layer: over the body (`front`) or under it (`back`). H8 (hw-weapons-v4): only as an exception
   *  to the layer the animation's weapon hand gives (`layerOfHand`), with its `why`. */
  z?: 'front' | 'back';
  /** H8: why this frame's layer is not its hand's (the body pivots, both hands in front, a hand across the torso). */
  why?: string;
  /** H7: the weapon hand is hidden behind the body; `at` is inferred from the shoulder and the arm (always `back`). */
  inferred?: true;
}

/** One animation of one class: its weapon hand and the frames that differ. H8 (user ruling 2026-12-13, hw-weapons-v4):
 *  the layer is derived from the hand (lead, the screen-left hand: behind the body; rear: in front), not stated; a
 *  frame's `z` is the explicit exception. */
export interface HandAnimation {
  weaponHand: WeaponHand;
  /** Pass RA E7: the hand of the off-hand weapon, for a class whose moves are `dual` only (the other hand than
   *  `weaponHand`); its layer is that hand's (H8) instead of the atlas `off` grip's recorded `z`. */
  offHand?: WeaponHand;
  frames?: Record<string, HandFrameOverride>;
}

export interface WeaponHandsData {
  /** Every animation's hero frames (a frame named by several animations, `ready`, is resolved by the caller's
   *  animation; a frame named by one belongs to it wherever it plays). */
  animations: Record<string, string[]>;
  /** Per sheet class: every animation it plays. */
  classes: Record<string, Record<string, HandAnimation>>;
  /** Frames on which a staff-family weapon is not shown although the class can hold one, with the reason (H5). */
  hiddenStaff?: Record<string, Record<string, string>>;
}
