/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1, 5.2): a class's attack moves, `weapon-motion.yaml` `attackMoves.<class>`.
 * A move is one attack animation of one class: the families it plays for, how the hero reaches the enemy, its keys in
 * play order with their frame counts, the hit effects and the step each lands on. Validated by
 * src/core/schemaValidationAttackMoves.ts, resolved by src/data/attackMoves.ts.
 */
import type { HitEffectName, HoldGroup, WeaponFamily } from './weapons.js';

/** How the hero reaches the enemy: `place` is no advance; the others are the attack choreography's paths. */
export const MOVE_PATHS = ['place', 'lunge', 'dash', 'leap'] as const;
export type MovePath = typeof MOVE_PATHS[number];

/** The overlay on one key (plan 5.2): the weapon's sprite, none, the item's second sprite, the item's own frames. */
export const OVERLAY_STATES = ['shown', 'hidden', 'drawn', 'named'] as const;
export type OverlayState = typeof OVERLAY_STATES[number];

/** Where the weapon is drawn (plan 5.2): `held` in the hand (the fist patch over it); `dual` one in each hand (the
 *  off hand at the frame's `off` grip); `float` and `mount` at the frame's recorded grip point and angle, over the
 *  body, with no fist patch and no hand rule (`float` bobs outside a move; `mount` never leaves the body). */
export const MOVE_PLACES = ['held', 'dual', 'float', 'mount'] as const;
export type MovePlace = typeof MOVE_PLACES[number];

/** Pass RA-F: a move draws 3 to 6 keys, `mv_<id>_k1..k<n>`; `n` is the highest key its sequence names. */
export const MOVE_KEYS_MAX = 6;
export type MoveKey = 1 | 2 | 3 | 4 | 5 | 6;

/** One step of a move's sequence: the drawn key (1 to 6, `mv_<id>_k<key>`) and the 60 fps frames it shows.
 *  `hold`: the key is held still (a frozen beat; the chronomancer's `k2 held`). `overlay`: the state on this step. */
export interface MoveStep { key: MoveKey; frames: number; hold?: boolean; overlay?: OverlayState; frame?: NamedStepFrame }

/** Pass RA E8: the item's own drawn frame an `overlay: named` step shows (`whirl` alternates the item's two whirl frames). */
export const NAMED_STEP_FRAMES = ['rest', 'wind', 'whirl', 'snap'] as const;
export type NamedStepFrame = typeof NAMED_STEP_FRAMES[number];

/** `weapon-motion.yaml` `places` (pass RA3): the float place's bob outside a move (`amplitude` native px up and down,
 *  one cycle every `period` frames) and how far the off hand's hit effect of a dual move sits from the first (screen px). */
export interface PlacesData { float: { bob: { amplitude: number; period: number } }; dual: { effectOffset: [number, number] } }

/** A hit effect and the sequence step (1-based; a key may repeat) it lands on, or `arrival` for a projectile's.
 *  Pass RA-F, `hand` (a `place: dual` move only): the effect is one hand's swing, drawn once: `main` at the target,
 *  `off` at the dual place's `effectOffset` from it and only when the off hand holds an item. Without it a dual
 *  move draws the effect for each hand that holds one, on the same step. */
export interface MoveEffect { step: number | 'arrival'; effect: HitEffectName; hand?: 'main' | 'off' }

/** A projectile: its sprite (a name of `projectiles.sprites`, or `weapon`: the equipped weapon's own sprite), the
 *  step it leaves on, whether it comes back to the hand and is tied to it by a line. */
export interface MoveProjectile {
  sprite: string; fromStep: number; returns?: boolean; tether?: boolean;
  /** Pass RA3 (the void walker): no travel. The weapon is hidden as the step starts, shown at the target for the
   *  flight's frames (the hit lands as they end), hidden again, and back at rest when the hero next stands at READY. */
  blink?: boolean;
}

/** The projectile sprite that is the equipped weapon's own overlay sprite. */
export const WEAPON_SPRITE = 'weapon';

/** A drawn projectile (weapon-motion.yaml `projectiles.sprites`): its sprite `glyph` (a key of the battle-fx atlas,
 *  pointing along +x; factory bead tf-dzs). Without the glyph, or until the atlas has loaded: a bar of `length` x
 *  `width` native px along its travel, the leading `head` px in the second colour (`#rrggbb`). */
export interface ProjectileSprite { length: number; width: number; head: number; colours: [string, string]; glyph?: string }

/** The muzzle flash (tf-dzs): `glyph`'s frames, each for `frames` 60 fps frames, at the muzzle as a projectile leaves
 *  a weapon of one of `families`. */
export interface MuzzleFlashData { glyph: string; frames: number; families: WeaponFamily[] }

/** `weapon-motion.yaml` `projectiles` (pass RA E4): `speed` screen px a frame, a flight of at least `minFrames`. */
export interface ProjectilesData {
  speed: number;
  minFrames: number;
  sprites: Record<string, ProjectileSprite>;
  /** The drawn sprite a weapon of a family flies, whichever drawn sprite its move names (a crossbow: the bolt). */
  families?: Partial<Record<WeaponFamily, string>>;
  flash?: MuzzleFlashData;
  tether: { width: number; colour: string };
}

/** `#rrggbb` as a number. */
export function hexColour(c: string): number {
  return parseInt(c.slice(1), 16);
}

export interface AttackMove {
  /** The families the move plays for; the literal `any` is every family (the barbarian line holds anything). */
  families: WeaponFamily[] | 'any';
  path: MovePath;
  sequence: MoveStep[];
  effects: MoveEffect[];
  place: MovePlace;
  projectile?: MoveProjectile;
  /** Pass RA-F: the step the action is presented on (the number, Miss, the result line, the enemy's reaction, the
   *  sounds): at or after the first effect's step, where the action is computed (src/data/attackMoves.ts
   *  `resolveStep`). Missing: the first effect's step. */
  resolve?: number;
}

export interface ClassMoves {
  /** The move for a family no move lists: always a plain melee move (no `place` path, projectile or overlay state). */
  fallback: string;
  /** The hold group whose grips a weapon outside the lists then uses. */
  fallbackGroup: HoldGroup;
  /** The overlay state on READY and every other frame outside a move. */
  rest: 'shown' | 'hidden';
  moves: Record<string, AttackMove>;
}

/** A move id: lower-case letters, digits and underscores (`shield_stab`; it names the frames `mv_<id>_k1`). */
export const MOVE_ID = /^[a-z][a-z0-9_]*$/;
/** A move's frame name: `mv_<id>_k1..k6` (a key) or `mv_<id>_b1..b6` (a bridge). The id is read greedily, so an id
 *  with underscores (or one that ends like a key, `feint_k1`) still parses one way: the last `_k<n>` / `_b<n>` is the key. */
export const MOVE_FRAME = /^mv_(.+)_(k|b)([1-6])$/;
/** A move's animation in `weaponHands`: `attack_mv_<id>`. */
export const MOVE_ANIM = /^attack_mv_([a-z][a-z0-9_]*)$/;

/** The frames of move `id` with `keys` keys in play order (pass RA-F): the bridge in `b1` (READY to key 1), key 1,
 *  then each later key followed by its bridge `b<i>` (to the next key; the last one back to READY). Three keys: b1,
 *  k1, k2, b2, k3, b3 (as the profiles' rows of weaponHands.animations). */
export function moveFrames(id: string, keys = 3): string[] {
  const out = ['b1', 'k1'];
  for (let i = 2; i <= keys; i++) out.push(`k${i}`, `b${i}`);
  return out.map((k) => `mv_${id}_${k}`);
}
