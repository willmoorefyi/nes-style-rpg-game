/**
 * Pass HW, D-HW48: the classes with a `<class>@hw` sheet in the built battle atlas, the one list the HW tests run
 * over (so a new class's sheet is tested the day it lands, not skipped), and the `copyOf` helpers they need. Importing
 * this registers every class's `copyOf` with src/data/classRows.ts, as ClassRegistry.init does in the game, so the
 * runtime reads a copy class's weapon-motion rows through its original here too.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parse } from 'yaml';
import type { CharacterClassData } from '../../src/types/index.js';
import { setClassCopies } from '../../src/data/classRows.js';

const root = process.cwd();
export const CLASS_DATA = parse(readFileSync(join(root, 'assets/data/classes.yaml'), 'utf8')) as CharacterClassData[];
setClassCopies(CLASS_DATA);

const atlas = JSON.parse(readFileSync(join(root, 'assets/sprites/battle-characters-ai.json'), 'utf8')) as
  { sheets: Record<string, { poses?: string[] }> };

/** Every class with an `@hw` sheet, in atlas order. */
export function hwClasses(): string[] {
  return Object.keys(atlas.sheets).filter((k) => k.endsWith('@hw')).map((k) => k.slice(0, -3));
}

/** The classic classes: the originals of classes.yaml (no `copyOf`). */
export function classicClasses(): string[] {
  return CLASS_DATA.filter((c) => c.copyOf === undefined).map((c) => c.id);
}

/** The class whose weapons `cls` equips (items.yaml `usableBy`): its `copyOf` class, else itself. */
export function equipClass(cls: string): string {
  return CLASS_DATA.find((c) => c.id === cls)?.copyOf ?? cls;
}
