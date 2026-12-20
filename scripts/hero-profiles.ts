/**
 * `npm run hero-profiles [-- --json FILE]` (pass HW, docs/HERO_WEAPON_PLAN.md 2.3): each class's weapon families,
 * the motion profiles they reach, the profiles its battle sheet must draw (D-HW43: the last step of each family's
 * list; the earlier steps are optional) and what each family plays on today's sheet. The art tools read the JSON.
 * Pass RA: a class with attack moves (weapon-motion.yaml `attackMoves`) also lists them.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { parse } from 'yaml';
import { classProfiles } from '../src/data/heroProfiles.js';
import { validateWeaponMotion } from '../src/core/schemaValidationWeaponMotion.js';
import type { CharacterClassData, ItemData } from '../src/types/index.js';

const read = (p: string): unknown => parse(readFileSync(p, 'utf-8'));
const items = read('assets/data/items.yaml') as ItemData[];
const classes = read('assets/data/classes.yaml') as CharacterClassData[];
const motion = validateWeaponMotion(read('assets/data/weapon-motion.yaml'));
// D-HW43: what each family plays on today's `<class>@hw` sheet (the first step of its list the sheet carries)
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf-8')) as { sheets: Record<string, { poses?: string[] }> };
const sheets = Object.fromEntries(Object.entries(atlas.sheets).flatMap(([id, s]) => (id.endsWith('@hw') && s.poses
  ? [[id.slice(0, -3), s.poses]] : [])));
const m = classProfiles(items, classes, motion, sheets);
for (const [id, c] of Object.entries(m)) {
  const opt = c.optional.length ? ` (optional ${c.optional.join(', ')})` : '';
  console.log(`${id.padEnd(18)} draw ${(c.drawn.join(', ') + opt).padEnd(40)} reach ${c.profiles.join(', ')}  (${c.families.join(', ')})`);
  // pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): a class's Remix families and its attack moves (* = the fallback move)
  if (c.classFamilies) console.log(`${''.padEnd(18)} class families ${c.classFamilies.join(', ')}`);
  for (const mv of c.moves ?? []) {
    console.log(`${''.padEnd(18)} move ${mv.id}${mv.fallback ? '*' : ''} [${mv.families.join(', ')}] ${mv.path}, ${mv.place}, frames ${mv.frames.join(' ')}`
      + `, keys ${mv.keys.join(' ')}${mv.drawn ? '' : ' (not on the sheet: plays the profile keys)'}`);
  }
  if (!c.resolved) continue;
  const plays = Object.entries(c.resolved).map(([f, r]) => `${f} ${r.profile === r.keys ? r.keys : `${r.profile}>${r.keys}`}${r.fellBack ? '!' : ''}`);
  console.log(`${''.padEnd(18)} plays ${plays.join(', ')}   (profile>keys; ! = global fallback)`);
}
const i = process.argv.indexOf('--json');
if (i >= 0) writeFileSync(process.argv[i + 1], JSON.stringify(m, null, 1) + '\n');
