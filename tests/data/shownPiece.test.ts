/**
 * Pass RW (docs/REMIX_GEAR_PLAN.md 14): which piece a hero's hand shows. Remix's instruments, tomes, fans and tools
 * are shield-slot pieces with a `family`; a class with a move drawn for that family shows the piece as its weapon.
 */
import { describe, expect, it } from 'vitest';
import { shownPiece } from '../../src/data/attackMoves.js';
import { profileStrikeFrame, strikeFrame } from '../../src/scenes/battle/weapon/gripPlacement.js';
import { MOTION } from '../helpers/raIsolation.js';

const rapier = { id: 'rapier', type: 'weapon', family: 'rapier' } as const;
const axe = { id: 'axe', type: 'weapon', family: 'axe' } as const;
const mandolin = { id: 'mandolin', type: 'armor', family: 'instrument' } as const;
const shield = { id: 'buckler', type: 'armor' } as const;
type Piece = { id: string; type: string; family?: typeof rapier.family | typeof axe.family | typeof mandolin.family };

describe('pass RW: shownPiece', () => {
  const shown = (cls: string, w: Piece | null, off: Piece | null) => shownPiece<Piece>(MOTION, cls, w, off);

  it('a shield, or no off-hand piece: the weapon', () => {
    expect(shown('bard', rapier, shield)).toBe(rapier);
    expect(shown('bard', rapier, null)).toBe(rapier);
    expect(shown('bard', null, shield)).toBeNull();
  });

  it('the weapon when the class has a move for its family (the bard\'s rapier beside a mandolin)', () => {
    expect(shown('bard', rapier, mandolin)).toBe(rapier);
  });

  it('the piece, as a weapon, when the class has a move for it and none for the weapon (the bard\'s axe), or no weapon', () => {
    expect(shown('bard', axe, mandolin)).toEqual({ ...mandolin, type: 'weapon' });
    expect(shown('bard', null, mandolin)).toEqual({ ...mandolin, type: 'weapon' });
  });

  it('the weapon when the class has a move for neither (a warrior with an axe and a mandolin)', () => {
    expect(shown('warrior', axe, mandolin)).toBe(axe);
  });
});

describe('pass RW: strike frames', () => {
  it('a profile\'s attack frames, and a move\'s keys and bridges only for strikeFrame', () => {
    expect(['slash_a', 'heavy_b', 'thrust_a', 'bow_b', 'attack'].every(profileStrikeFrame)).toBe(true);
    expect(['ready', 'walk_a', 'cast', 'mv_lash_k2'].some(profileStrikeFrame)).toBe(false);
    expect(['mv_lash_k2', 'mv_lash_b1', 'slash_a'].every(strikeFrame)).toBe(true);
    expect(strikeFrame('ready')).toBe(false);
  });
});
