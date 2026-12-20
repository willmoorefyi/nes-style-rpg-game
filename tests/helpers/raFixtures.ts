/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1, 6): fixture attack moves. The live weapon-motion.yaml has an `attackMoves`
 * row only for the pairs whose art has landed (the legionnaire pair), so the tests exercise moves on the live data
 * with these rows in place of the live ones: the plan's own hunter example, the pilot's legionnaire, a bard and a
 * beastmaster (a claw move for bare hands).
 */
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import type { ClassMoves } from '../../src/types/attackMoves.js';
import type { WeaponMotionData } from '../../src/types/weapons.js';
import { RAW_MOTION } from './raIsolation.js';

const melee = (frames: [number, number, number]) => frames.map((f, i) => ({ key: (i + 1) as 1 | 2 | 3, frames: f }));

export const FIXTURE_MOVES: Record<string, ClassMoves> = {
  legionnaire: {
    fallback: 'stab', fallbackGroup: 'sword', rest: 'shown',
    moves: {
      stab: { families: ['sword', 'spear'], path: 'lunge', sequence: melee([8, 6, 8]), effects: [{ step: 2, effect: 'stab' }], place: 'held' },
    },
  },
  hunter: {
    fallback: 'cut', fallbackGroup: 'knife', rest: 'shown',
    moves: {
      shoot: {
        families: ['bow', 'crossbow'], path: 'place',
        sequence: [{ key: 1, frames: 10 }, { key: 2, frames: 12, overlay: 'drawn' }, { key: 3, frames: 8 }],
        effects: [{ step: 'arrival', effect: 'arrow' }], place: 'held', projectile: { sprite: 'arrow', fromStep: 3 },
      },
      cut: { families: ['knife'], path: 'dash', sequence: melee([6, 6, 8]), effects: [{ step: 2, effect: 'slash' }], place: 'held' },
    },
  },
  bard: {
    fallback: 'flourish', fallbackGroup: 'fencing', rest: 'shown',
    moves: {
      strum: { families: ['instrument'], path: 'place', sequence: melee([8, 10, 8]), effects: [{ step: 2, effect: 'blunt' }], place: 'held' },
      flourish: { families: ['rapier', 'knife'], path: 'lunge', sequence: melee([8, 6, 10]), effects: [{ step: 2, effect: 'stab' }], place: 'held' },
    },
  },
  beastmaster: {
    fallback: 'cut', fallbackGroup: 'knife', rest: 'shown',
    moves: {
      crack: {
        families: ['whip'], path: 'place', sequence: [{ key: 1, frames: 8, overlay: 'named', frame: 'wind' }, { key: 2, frames: 6, overlay: 'named', frame: 'snap' }, { key: 3, frames: 8 }],
        effects: [{ step: 2, effect: 'whip' }], place: 'held',
      },
      cut: { families: ['knife', 'axe'], path: 'dash', sequence: melee([6, 6, 8]), effects: [{ step: 2, effect: 'slash' }], place: 'held' },
      rake: { families: ['claw'], path: 'leap', sequence: melee([6, 6, 8]), effects: [{ step: 2, effect: 'claw' }], place: 'held' },
    },
  },
};

/** Pass RA-F: the barbarian's `cross` as a six-key move (the row its six-key sheet goes live with): the main-hand
 *  weapon swings on step 2 (a swipe, no number), the off-hand weapon on step 4, where the action is presented. */
export const SIX_KEY_CROSS: ClassMoves = {
  fallback: 'cross', fallbackGroup: 'sword', rest: 'shown',
  moves: {
    cross: {
      families: 'any', path: 'lunge', place: 'dual', resolve: 4,
      sequence: [{ key: 1, frames: 8 }, { key: 2, frames: 6 }, { key: 3, frames: 6 }, { key: 4, frames: 6 }, { key: 5, frames: 8 }, { key: 6, frames: 8 }],
      effects: [{ step: 2, effect: 'slash', hand: 'main' }, { step: 4, effect: 'slash', hand: 'off' }],
    },
  },
};

/** The raw weapon-motion.yaml with `moves` as its `attackMoves`; the classes that gain a row lose their `override`
 *  (the validator refuses both), as they will when their moves land. */
export function rawWithMoves(moves: Record<string, unknown> = FIXTURE_MOVES): Record<string, unknown> {
  const classes = Object.fromEntries(Object.entries(RAW_MOTION.classes as Record<string, Record<string, unknown>>)
    .map(([id, c]) => [id, Object.fromEntries(Object.entries(c).filter(([k]) => !(k === 'override' && id in moves)))]));
  return { ...RAW_MOTION, classes, attackMoves: moves };
}

/** The live motion data with the fixture moves, validated. */
export function motionWithMoves(moves: Record<string, unknown> = FIXTURE_MOVES): WeaponMotionData {
  return validateWeaponMotion(rawWithMoves(moves));
}

/** The frames of move `id` a sheet would carry: its three keys and three bridges. */
export const moveFramesOf = (id: string): string[] => ['b1', 'k1', 'k2', 'b2', 'k3', 'b3'].map((k) => `mv_${id}_${k}`);
