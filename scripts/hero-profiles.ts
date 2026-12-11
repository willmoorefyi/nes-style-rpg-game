/**
 * `npm run hero-profiles [-- --json FILE]` (pass HW, docs/HERO_WEAPON_PLAN.md 2.3): each class's weapon families,
 * the motion profiles they reach and the profiles its battle sheet must draw. The art tools read the JSON.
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
const m = classProfiles(items, classes, motion);
for (const [id, c] of Object.entries(m)) {
  console.log(`${id.padEnd(18)} draw ${c.drawn.join(', ').padEnd(40)} reach ${c.profiles.join(', ')}  (${c.families.join(', ')})`);
}
const i = process.argv.indexOf('--json');
if (i >= 0) writeFileSync(process.argv[i + 1], JSON.stringify(m, null, 1) + '\n');
