/**
 * Pass HW, D-HW48 (docs/HERO_WEAPON_PLAN.md; docs/HERO_NEW_CLASS_ART_PLAN.md 6): the one resolver of a per-class row
 * of weapon-motion.yaml (`weaponHands.classes`, `twoStick.tuck.classes`, `idleHold.classes`, `midGrip.classes`,
 * `carryGrip.classes`, `classes.<id>.preview`). A class's own row always wins; a class without one reads the row of
 * its `copyOf` class (classes.yaml). One hop: only an original can be copied (schemaValidationClasses.ts), so every
 * new class copies a classic class. Rows measured on a class's own drawing (the nunchaku tuck points, the
 * party-creation preview) are still written per class where the copied ones do not fit.
 * The copies are registered by ClassRegistry.init (tests: `setClassCopies`). Python twin: assets-src/gen/hero_hw_rows.py.
 */
import type { CharacterClassData } from '../types/index.js';

let copies: ReadonlyMap<string, string> = new Map();

/** Register every class's `copyOf` (ClassRegistry.init; an empty list clears it). */
export function setClassCopies(classes: Iterable<Pick<CharacterClassData, 'id' | 'copyOf'>>): void {
  const m = new Map<string, string>();
  for (const c of classes) if (c.copyOf !== undefined) m.set(c.id, c.copyOf);
  copies = m;
}

/** The class `cls` is a copy of, or undefined (an original, or an unknown class). */
export function copyOfClass(cls: string): string | undefined {
  return copies.get(cls);
}

const own = <T>(rows: Readonly<Record<string, T>> | undefined, id: string | undefined): T | undefined =>
  (rows && id !== undefined && Object.prototype.hasOwnProperty.call(rows, id) ? rows[id] : undefined);

/** The row of class `cls` in a per-class table: its own, else its `copyOf` class's, else undefined. */
export function classRow<T>(rows: Readonly<Record<string, T>> | undefined, cls: string): T | undefined {
  return own(rows, cls) ?? own(rows, copyOfClass(cls));
}

/** One field of a per-class row, resolved field by field: the class's own value, else its `copyOf` class's (a class
 *  with a row that leaves the field out still inherits it: `classes.<id>.preview` beside an `override`). */
export function classField<T, V>(rows: Readonly<Record<string, T>> | undefined, cls: string,
  pick: (row: T) => V | undefined): V | undefined {
  const mine = own(rows, cls);
  const theirs = own(rows, copyOfClass(cls));
  return (mine !== undefined ? pick(mine) : undefined) ?? (theirs !== undefined ? pick(theirs) : undefined);
}
