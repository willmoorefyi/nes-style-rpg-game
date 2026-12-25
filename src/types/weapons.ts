/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.2, 2.3): weapon families, motion profiles and the drawn keys of each profile.
 * The family is a weapon's gameplay tag (`items.yaml` `family`); a profile is how a hero uses it in battle.
 */
import type { WeaponHandsData } from './weaponHands.js';
import type { ClassMoves, PlacesData, ProjectilesData } from './attackMoves.js';

/** The original's families, then Remix's (P6), then pass RA's 13 (docs/REMIX_ATTACK_PLAN.md 3). */
export const WEAPON_FAMILIES = ['sword', 'katana', 'great_sword', 'rapier', 'knife', 'axe', 'hammer', 'staff',
  'nunchaku', 'claw', 'spear', 'bow', 'gun', 'instrument', 'tome', 'tool',
  'polearm', 'crossbow', 'pistol', 'whip', 'flail', 'mace', 'kusarigama', 'scythe', 'chakram', 'fan', 'harpoon',
  'flask', 'orb', 'musket'] as const;   // `musket`: pass RG's long gun (mainline), beside pass RA's `gun`: one name is still to be chosen
export type WeaponFamily = typeof WEAPON_FAMILIES[number];

/** Pass RA (plan 3): the hold groups, the families one rod render stands for. The first seven are the names a
 *  `<class>@hw` sheet's `bladeHold.groups` already carry; `float` and `mount` have no default family. */
export const HOLD_GROUPS = ['knife', 'sword', 'fencing', 'heavy', 'pole', 'nunchaku', 'fist', 'longgun', 'bow', 'object',
  'float', 'mount'] as const;
export type HoldGroup = typeof HOLD_GROUPS[number];

export const MOTION_PROFILES = ['slash', 'heavy', 'thrust', 'bludgeon', 'flail', 'punch', 'bow', 'gun', 'throw',
  'shoot', 'lash'] as const;
export type MotionProfile = typeof MOTION_PROFILES[number];

/** The three drawn keys of each profile, in play order; the second is the contact frame. `bludgeon` draws none: it
 *  plays the `slash` keys (`KEYS_FROM`), and so
 *  does `throw` (pass RG, the chakram: the slash is the throwing arm; the hero stays in place) and `lash` (the whip);
 *  `shoot` plays the `thrust` keys (the arm held out: a bow, a gun or an orb on a sheet with no bow or gun keys). */
export const PROFILE_KEYS = {
  slash: ['wind', 'strike', 'follow'],
  heavy: ['raise', 'strike', 'follow'],
  thrust: ['draw', 'lunge', 'recover'],
  flail: ['wind', 'whirl', 'snap'],
  punch: ['chamber', 'jab', 'recover'],
  bow: ['draw', 'hold', 'release'],
  gun: ['aim', 'fire', 'recover'],
} as const;
export type DrawnProfile = keyof typeof PROFILE_KEYS;
export const KEYS_FROM: Partial<Record<MotionProfile, DrawnProfile>> = { bludgeon: 'slash', throw: 'slash', shoot: 'thrust', lash: 'slash' };

/** Pass RA (plan 5.1): the keys of a class's move `<id>`: the frames `mv_<id>_k1` .. `k<n>`, bridges `mv_<id>_b1` .. `b<n>`
 *  (pass RA-F: n is 3 to 6). */
export type MoveKeys = `mv_${string}`;
export type MoveFrame = `${MoveKeys}_k${1 | 2 | 3 | 4 | 5 | 6}`;

/** A profile's atlas frame name, e.g. `slash_strike`, or a move's key (`mv_stab_k2`). */
export type ProfileFrame = { [P in DrawnProfile]: `${P}_${typeof PROFILE_KEYS[P][number]}` }[DrawnProfile] | MoveFrame;

/** D-HW43: a family's attack motions, most wanted first: one profile, or an ordered list whose first step the hero's
 *  sheet carries plays (`staff: [heavy, bludgeon]`); only the last step's keys are required of a sheet. */
export type ProfileList = MotionProfile | MotionProfile[];

/** The fallback chain's last step: the core key every sheet has. */
export type ChainStep = MotionProfile | 'attack';

export interface ProfileMotion {
  /** Whether the hero runs in to the target (melee) or acts from its place (bow, gun). */
  advance: boolean;
  /** Frames each drawn key shows, in play order (60 fps). */
  frames: [number, number, number];
  /** The hit effect `profileEffects` draws on the contact frame. */
  effect: HitEffectName;
  /** Pass RG, with `advance: false`: what flies to the target. `weapon`: the weapon itself, and it comes back (the
   *  chakram). `shot`: a small streak that flies out and does not come back (an arrow, a ball, an orb's bolt). */
  projectile?: 'weapon' | 'shot';
}

export const HIT_EFFECTS = ['slash', 'impact', 'stab', 'blunt', 'whip', 'punch', 'claw', 'arrow', 'shot'] as const;
export type HitEffectName = typeof HIT_EFFECTS[number];

/** `assets/data/weapon-motion.yaml`. */
export interface WeaponMotionData {
  /** Each family's default profile, or its ordered list of profiles (D-HW43). */
  families: Record<WeaponFamily, ProfileList>;
  profiles: Record<MotionProfile, ProfileMotion>;
  /** The profile a hero with no weapon uses. */
  unarmed: MotionProfile;
  /** Tried in order after the family's own list when a sheet lacks all its keys; always ends on `attack`. */
  fallback: ChainStep[];
  /** Per class: family -> profile (or list) overrides (U3), and the weapon its party-creation preview shows. */
  classes: Record<string, { override?: Partial<Record<WeaponFamily, ProfileList>>; preview?: string }>;
  /** Pass RA (plan 3): each hold group's default families; every family is in exactly one. */
  holdGroups?: Partial<Record<HoldGroup, WeaponFamily[]>>;
  /** The shared rod (ruling 2026-12-21): per hold group, how its weapons sit on a class's one base rod. */
  sharedRod?: Partial<Record<HoldGroup, SharedRodRule>>;
  /** Pass RA (plan 4, 5.1): per class, the weapon families it uses in Remix (the preview's items until RX5). */
  classFamilies?: Record<string, WeaponFamily[] | 'any'>;
  /** Pass RA (plan 5.1): per class, its attack moves. A class with a row plays them instead of the profile map. */
  attackMoves?: Record<string, ClassMoves>;
  /** Pass RA E4 (plan 5.2): the projectiles' speed and the drawn sprites (arrow, shot). */
  projectiles?: ProjectilesData;
  /** Pass RA3 (plan 5.2): the float place's bob and the dual place's second hit effect. */
  places?: PlacesData;
  /** D-HW34: the families held upright, foot on the floor, in the standing-hold frames (src/scenes/battle/weapon/idleHold.ts). */
  idleHold?: IdleHoldData;
  /** D-HW36: a weapon that would sink through the ground is turned toward level about its grip (groundRule.ts). */
  groundRule?: GroundRuleData;
  /** D-HW37: the families held at their midpoint on every frame but a planted hold and a drop grip (midGrip.ts). */
  midGrip?: MidGripData;
  /** D-HW38: the weapon hand of every animation of every class, its layer, the per-animation grip overrides
   *  (src/scenes/battle/weapon/weaponHands.ts). */
  weaponHands?: WeaponHandsData;
  /** D-HW39 (hw-weapons-v4): the families gripped near the head on the idle and walk frames (carryGrip.ts). */
  carryGrip?: CarryGripData;
  /** D-HW45: the families drawn as two sticks and a chain (src/scenes/battle/weapon/twoStick.ts). */
  twoStick?: TwoStickData;
  /** D-HW48: the walk and run cycles' frame times (src/scenes/battle/weapon/heroCycles.ts). */
  cycles?: CyclesData;
}

/** One `sharedRod` row: `mid`, the fist's place along the weapon from its foot; `upright` / `level`, the animations
 *  whose frames stand the weapon up / point it at the enemy; `copy`, the families whose holders keep a drawn copy
 *  of the group on the non-attack sheets. Baked into `bladeHold.groups` by the importer; the engine reads the atlas. */
export interface SharedRodRule {
  mid?: number; upright?: string[]; level?: string[]; copy?: WeaponFamily[]; guard?: SharedRodGuard; turn?: SharedRodTurn;
  layer?: SharedRodLayer;
}
/** A row's `layer` (RA-I-102): on a frame whose base rod is behind the figure, the group's weapon is drawn in front
 *  when less than `show` (a share) of the first `reach` px of its line from the fist would lie off the figure;
 *  `width` (odd px; the fist group's claw): a band that wide about the line, from the fist on, instead of the line. */
export interface SharedRodLayer { reach: number; show: number; width?: number }
/** A row's `guard` (ruling 2026-12-22, the bard pair): on a class whose base group is one of `base`, the frames of
 *  each animation of `angles` hold the group's weapon at that 32-angle index instead of the base rod's angle. */
export interface SharedRodGuard { base: HoldGroup[]; angles: Record<string, number> }
/** A row's `turn` (the user's choice, 2026-12-23, RA-I-223: an instrument lies back across the body): on a class of
 *  `classes` whose base group is the row's, the class's one rod is held at the 32-angle index given on the frames of
 *  each animation of `angles` and on every frame of each attack move of `moves`, instead of the drawn angle. */
export interface SharedRodTurn { classes: string[]; angles?: Record<string, number>; moves?: Record<string, number> }

/** `weapon-motion.yaml` `cycles` (D-HW48; decision N5, user 2026-12-18): 60 fps frames each key of a cycle shows. */
export interface CyclesData {
  walk: number;
  run: number;
  /** A sheet with no run key plays its walk keys for the run at this share of the walk's frame time. */
  runFromWalk: number;
}

/** `weapon-motion.yaml` `twoStick` (D-HW45, the nunchaku; user ruling 2026-12-18). Native px of the hero's cell. */
export interface TwoStickData {
  /** Pass RA E8: every family drawn as a handle, chain links and a head (the nunchaku: two sticks) off its move's keys. */
  families: WeaponFamily[];
  /** Pass RA E8: the chain families that show the item's `rest` named frame at the grip instead (the whip, coiled). */
  coiled?: WeaponFamily[];
  /** Native px between chain links. */
  step: number;
  /** The hanging stick's top: `forward` px toward the facing side and `drop` px below the held stick's tip; under a
   *  raised held stick at least `clear` px forward of the fist. */
  hang: { forward: number; drop: number; clear: number };
  /** The READY tuck: on `frames`, per class, the held stick's angle index (`hold`), where the chain ends (`pit`), and
   *  the second stick behind the body: its chain end (`stick`) and the angle index it points (`a`). */
  tuck?: { frames: string[]; classes: Record<string, { hold: number; pit: [number, number]; stick: [number, number]; a: number }> };
  /** RA-I-222: a headed chain weapon (a flail) on a move's keys but its hit key (chainSwing.ts): the head points the
   *  way the handle did `lag` angle steps ago, pulled down by `sag` (a share of that unit vector), on `chain` px of
   *  links; a handle that turned less than `minTurn` steps since the frame before lets it hang. `heads`: per sheet
   *  class, per move frame, the hand-set angle index the head points from the handle's tip instead (24 = down). */
  swing?: { lag: number; sag: number; chain: number; minTurn: number; heads?: Record<string, Record<string, number>> };
}

/** `weapon-motion.yaml` `carryGrip` (D-HW39, the hammer carry, user ruling 2026-12-13). */
export interface CarryGripData {
  families: WeaponFamily[];
  /** The animations (weaponHands.animations) it applies in: idle and walk. */
  animations: string[];
  /** Where the fist sits along the weapon, from its foot (0) to its head (1): near the head, [0.7, 0.9]. */
  fraction: number;
  /** Per sheet class, per hero frame (or `<frame>@<animation>`), the carried weapon's angle (degrees, 32-angle grid). */
  classes?: Record<string, { angles?: Record<string, number> }>;
}

/** `weapon-motion.yaml` `midGrip` (D-HW37, the staff handling rules). */
export interface MidGripData {
  families: WeaponFamily[];
  /** Where the fist sits along the pole, from its foot (0) to its head (1): 0.5 is the midpoint. */
  fraction: number;
  /** Per sheet class: its own fraction, and per hero frame a fraction or an end-for-end `flip` about the hand.
   *  S9-S11 (hw-weapons-v2): the per-frame fraction and the flip are retired; per hero frame the staff's own angle. */
  classes?: Record<string, MidGripClass>;
}

export interface MidGripClass {
  /** S9: one place along the pole on every frame of the class, 0.4-0.6 (0.5 unless a visual reason is stated). */
  fraction?: number;
  /** S11: per hero frame, the staff's angle (degrees on the 32-angle grid) in place of the recorded grip's.
   *  D-HW38: a key `<frame>@<animation>` gives the frame's angle inside that animation only (READY inside the walk). */
  angles?: Record<string, number>;
}

/** `weapon-motion.yaml` `groundRule` (D-HW36). */
export interface GroundRuleData {
  /** Native px the weapon's lowest px may sit below the ground line (footRow + 1) before the rule moves it. */
  tolerance: number;
  /** The most the rule turns the weapon (degrees, whole 11.25-degree steps; never past level). */
  maxTurn: number;
  /** Native px the weapon may slide along its own axis, after the turn, to rest its low end on the line. */
  slide: number;
}

/** `weapon-motion.yaml` `idleHold` (D-HW34). */
export interface IdleHoldData {
  /** D-HW36: each hold names its families and hero frames (the staff: READY, its breathing drop and, since D-HW35,
   *  the kneel's four; the axe and hammer: the kneel). A (family, frame) pair is in one hold at most. */
  holds: HoldSet[];
  /** The hold angle (90 = up). */
  angle: number;
  /** Native px of the weapon that must stay above the fist when planted; else it is held at its own grip. */
  minHead: number;
  /** Per sheet class (the `<class>@hw` id without its suffix): the axis shifted `dx` native px, another `angle`. */
  classes: Record<string, IdleHoldClass>;
}

/** D-HW36: one hold of `idleHold.holds`: its families, its hero frames, its own `angle` and `minHead` (else the
 *  block's; a class's override still wins over the hold's angle). */
export interface HoldSet {
  families: WeaponFamily[];
  frames: string[];
  angle?: number;
  minHead?: number;
  /** The sheet classes it holds for (all when missing): a class whose planted head would cross its face keeps the
   *  recorded grip, rested by the ground rule. */
  forClasses?: string[];
  /** D-HW38 ruling 2: the animations (weaponHands.animations) it holds in; a frame shown inside another animation
   *  (READY inside the walk) is not planted. Every animation when missing; an unknown animation always holds. */
  animations?: string[];
}

/** D-HW35: a class's hold override, optionally per hero frame (`frames`); a frame's field wins over the class's. */
export interface IdleHoldClass extends IdleHoldOverride {
  frames?: Record<string, IdleHoldOverride>;
}

/** The fields of a hold override. `fist`: the hold point (cell native px) instead of the recorded grip's; `z`: the
 *  weapon over (`front`) or under (`back`) the body instead of the grip's z. */
export interface IdleHoldOverride {
  dx?: number;
  angle?: number;
  fist?: [number, number];
  z?: 'front' | 'back';
}
