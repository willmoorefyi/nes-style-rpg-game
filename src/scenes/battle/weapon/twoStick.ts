/**
 * Pass RA E8 (docs/REMIX_ATTACK_PLAN.md 5.2): the general form. Every family of weapon-motion.yaml
 * `twoStick.families` (the nunchaku, the flail, the kusarigama) is drawn this way on every frame but a move's
 * `overlay: named` steps and the nunchaku's flail keys: the held piece is the handle, the hanging piece the head
 * (the weapon art's `twoStick.head`; without one the handle's own frames, the nunchaku's second stick). A family of
 * `twoStick.coiled` (the whip) shows its `rest` named frame at the grip instead (HeroWeaponView's named path).
 * Pass HW, D-HW45 (docs/HERO_WEAPON_PLAN.md): the two-stick nunchaku. Pure. On every frame but the flail keys (which
 * keep their drawn frames, gripPlacement.ts `namedFrame`) a nunchaku is two separate sticks and a chain: the held
 * stick through the fist at the frame's grip angle, chain links from its far tip, and the second stick hanging from
 * the chain straight down, a little toward the facing side (screen-left); a hanging stick that would pass the floor
 * leans forward until its butt rests on it; under a raised stick it hangs clear of the fist, and from a stick that
 * points back (screen-right) it hangs past the tip on that side, so it is never beside or across the held one.
 * On the `tuck` frames (READY and its breathing drop) of a class with a row, the held stick stands at the row's
 * `hold` angle in front of the body with the fist over it, the chain runs to `pit` (the gap under the weapon arm),
 * and the second stick lies BEHIND the body, so only the part that passes the back shows.
 * Data: weapon-motion.yaml `twoStick`; art: the weapon's 32 stick angles and its atlas `twoStick` (link, reach,
 * length). Native px of the hero's cell throughout. The Python twin is assets-src/gen/hero_hw_nunchaku.py.
 */
import type { TwoStickData } from '../../../types/weapons.js';
import { classRow } from '../../../data/classRows.js';
import { ANGLE_STEP, WEAPON_ANGLES, angleIndex, namedFrame, type Grip, type WeaponFrame } from './gripPlacement.js';

/** The art's measures: the fist's distance to the stick's chain end, and the stick's whole length. Pass RA E8:
 *  `head`, the far piece's length when it is not a second stick (a flail's ball), for the floor rule. A negative
 *  `reach`: the chain leaves the butt, behind the fist (the kusarigama's sickle is the handle). */
export interface StickArt { reach: number; length: number; head?: { length: number } }

export interface TwoStickLayout {
  /** The held stick's grip: the fist's point, its 32-angle index, its layer. */
  held: Grip;
  /** Each chain link's centre, on layer `linkZ`. */
  links: [number, number][];
  linkZ: 'front' | 'back';
  /** The second stick: its angle index (the way its chain end points), its chain end, its layer. */
  second: { a: number; end: [number, number]; z: 'front' | 'back' };
  tuck: boolean;
}

/** The 32-angle index of a stick whose chain end points up: it hangs from it. */
export const HANG_UP = 8;
/** sin(22.5 deg): a held stick pointing higher than this above level is "raised". */
const RAISED = 0.38;

/** The unit vector a stick at angle index `a` points (0 = screen-left, 8 = up; y grows down). */
export function stickDir(a: number): [number, number] {
  const r = (a * ANGLE_STEP * Math.PI) / 180;
  return [-Math.cos(r), -Math.sin(r)];
}

/** Whether the two-stick rule draws a weapon of `family` on hero frame `frame` (every frame but the flail keys). */
export function twoStickApplies(cfg: TwoStickData | undefined, family: string | undefined, frame: string): boolean {
  return !!cfg && family !== undefined && (cfg.families as string[]).includes(family) && namedFrame(frame) === 'rest';
}

/** The hanging stick's angle index: upright, or leaned forward by whole steps until its butt is on `floor`. */
export function hangAngle(topY: number, length: number, floor: number | undefined): number {
  if (floor === undefined || topY + length <= floor) return HANG_UP;
  for (let a = HANG_UP; a > 0; a--) if (topY + length * -stickDir(a)[1] <= floor) return a;
  return 1;
}

/** Where the stick frame of angle `a` goes (its top-left) so that its chain end is at `end`. */
export function stickTopLeft(frames: readonly WeaponFrame[], a: number, end: readonly [number, number], reach: number): [number, number] {
  const [dx, dy] = stickDir(a);
  return [end[0] - (frames[a][4] + dx * reach), end[1] - (frames[a][5] + dy * reach)];
}

/** The two sticks and the chain of class `cls` on `frame`, held at grip `g`; `floor`: the ground line (footRow + 1). */
export function twoStickLayout(cfg: TwoStickData, cls: string, frame: string, g: Grip, stick: StickArt,
  floor: number | undefined): TwoStickLayout {
  // D-HW48: the class's own tuck row, else its `copyOf` class's (classRows.ts)
  const tuck = cfg.tuck?.frames.includes(frame) ? classRow(cfg.tuck.classes, cls) : undefined;
  const a = tuck ? ((tuck.hold % WEAPON_ANGLES) + WEAPON_ANGLES) % WEAPON_ANGLES : angleIndex(g);
  const z = tuck ? 'front' : g.z;
  const [dx, dy] = stickDir(a);
  const tip: [number, number] = [g.x + dx * stick.reach, g.y + dy * stick.reach];
  let pit: [number, number];
  let second: TwoStickLayout['second'];
  if (tuck) {
    pit = [tuck.pit[0], tuck.pit[1]];
    second = { a: ((tuck.a % WEAPON_ANGLES) + WEAPON_ANGLES) % WEAPON_ANGLES, end: [tuck.stick[0], tuck.stick[1]], z: 'back' };
  } else {
    const h = cfg.hang;
    // raised: clear of the fist; pointing back (screen-right): past the tip on that side; else forward of the tip.
    // A chain at the butt (a negative reach: the kusarigama, factory bead tf-cmc) always hangs clear of the fist,
    // forward of it: the butt lies by the body, and under or behind it the weight would be lost
    const x = stick.reach < 0 || dy < -RAISED ? Math.min(tip[0] - h.forward, g.x - h.clear)
      : dx > RAISED ? tip[0] + h.forward : tip[0] - h.forward;
    pit = [x, tip[1] + h.drop];
    second = { a: hangAngle(pit[1], stick.head?.length ?? stick.length, floor), end: pit, z };
  }
  const n = Math.max(1, Math.round(Math.hypot(pit[0] - tip[0], pit[1] - tip[1]) / cfg.step));
  const links: [number, number][] = [];
  for (let i = 1; i < n + (tuck ? 1 : 0); i++) links.push([tip[0] + ((pit[0] - tip[0]) * i) / n, tip[1] + ((pit[1] - tip[1]) * i) / n]);
  return { held: { x: g.x, y: g.y, a, angle: a * ANGLE_STEP, z }, links, linkZ: z, second, tuck: !!tuck };
}
