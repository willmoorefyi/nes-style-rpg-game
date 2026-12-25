import type { CharacterClassData, SpellData } from '../../types/index.js';
import type { Character } from '../../entities/Character.js';
import { ClassRegistry } from '../../data/ClassRegistry.js';
import { classLabel } from '../../data/classLabel.js';

/** The 12 classic classes the original's learn lists name (pass CG-7). */
const CLASSIC = new Set(['warrior', 'knight', 'thief', 'ninja', 'monk', 'master', 'red_mage', 'red_wizard', 'white_mage',
  'white_wizard', 'black_mage', 'black_wizard']);

/**
 * Whether a class may learn `spell`: its school's level reaches the spell's and, for a classic class or a copy of one,
 * the NES original's per-spell list (`learnBy`, pass CG-7) names it. The homage classes that copy no classic class keep the
 * level rule alone (D-CG22).
 */
export function classCanLearn(cls: CharacterClassData, spell: SpellData): boolean {
  if (cls.spellLevels[spell.type] < spell.level) return false;
  const id = cls.copyOf ?? cls.id;
  return !spell.learnBy || !CLASSIC.has(id) || spell.learnBy.includes(id);
}

/**
 * Who can learn `spell`, as class abbreviations (classes.yaml `abbr`) in class order: the base classes that may learn it,
 * plus the classes of `party` that `canLearn` accepts, upgraded ones included ("Learn: WHM RDM WHW" with a White Wizard
 * along).
 */
export function learnersLine(spell: SpellData, party: readonly Character[] = []): string {
  const partyClasses = new Set(party.filter((c) => canLearn(c, spell)).map((c) => c.classData.id));
  const ids = ClassRegistry.getAll()
    .filter((c) => partyClasses.has(c.id) || (!c.upgradeFrom && classCanLearn(c, spell)))
    .map((c) => classLabel(c));
  return `Learn: ${ids.length > 0 ? ids.join(' ') : '-'}`;
}

/** Whether `c`'s class can learn `spell` (the level cap and the original's list). */
export function canLearn(c: Character, spell: SpellData): boolean {
  return classCanLearn(c.classData, spell);
}
