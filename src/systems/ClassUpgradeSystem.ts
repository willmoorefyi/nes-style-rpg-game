import type { Character } from '../entities/Character.js';
import type { GameFlags } from '../core/GameFlags.js';
import type { CharacterClassData } from '../types/index.js';

/** Base class → upgraded class mapping (the original's class upgrades) */
export const CLASS_UPGRADES: Record<string, string> = {
  dark_fighter_hero: 'death_knight_hero', // pass CD-K (docs/CLASS_DARKFIGHTER_PLAN.md D-DK2)
  landsknecht: 'dragoon', // pass CL (docs/CLASS_LANCE_PLAN.md D-CL2)
  warrior: 'knight',
  thief: 'ninja',
  monk: 'master',
  white_mage: 'white_wizard',
  black_mage: 'black_wizard',
  red_mage: 'red_wizard',
  barbarian: 'berserker', // pass CB (docs/CLASS_BARBARIAN_PLAN.md D-CB3)
  jester: 'harlequin', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  automaton: 'android', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  gravity_adept: 'void_walker', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  aeronaut: 'sky_captain', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  dancer_hero: 'blade_dancer', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  diver: 'abyssal_knight', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  witch_hunter: 'inquisitor', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  clockmaker: 'chronomancer', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  tinker: 'machinist', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  apothecary: 'plague_doctor', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  fencer: 'duelist', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  bard: 'virtuoso', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  shieldmaiden: 'valkyrie', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  arquebusier: 'rifleman', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  scholar_hero: 'sage_hero', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  rune_knight: 'mystic_warrior', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  warlock: 'necromancer', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  beastmaster: 'summoner', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  shaman: 'druid', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  legionnaire: 'centurion', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  hunter: 'ranger', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  cleric: 'paladin', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
  ronin: 'samurai', // pass CB (docs/CLASS_BARBARIAN_PLAN.md 11)
};

/** Set of upgraded class IDs for quick lookup */
const UPGRADED_CLASSES = new Set(Object.values(CLASS_UPGRADES));

/**
 * Check if a character is eligible for class upgrade: a base class, and the upgrading NPC's `actionFlag` set (GAP-8:
 * the flag is data, e.g. the Ordeal's seal; an NPC without one upgrades at once).
 */
export function canUpgrade(character: Character, flags: GameFlags, actionFlag?: string): boolean {
  if (actionFlag !== undefined && !flags.has(actionFlag)) return false;
  const classId = character.classData.id;
  return classId in CLASS_UPGRADES && !UPGRADED_CLASSES.has(classId);
}

/** Perform a class upgrade on a single character. Returns the new class name or null if ineligible. */
export function performUpgrade(
  character: Character,
  classRegistry: Map<string, CharacterClassData>,
): string | null {
  const upgradeId = CLASS_UPGRADES[character.classData.id];
  if (!upgradeId) return null;
  const newClass = classRegistry.get(upgradeId);
  if (!newClass) return null;
  character.upgrade(newClass);
  return newClass.name;
}

/** Upgrade all eligible party members (see canUpgrade for `actionFlag`). Returns a message per upgraded character. */
export function upgradeParty(
  party: Character[],
  flags: GameFlags,
  classRegistry: Map<string, CharacterClassData>,
  actionFlag?: string,
): string[] {
  const messages: string[] = [];
  for (const member of party) {
    if (canUpgrade(member, flags, actionFlag)) {
      const oldName = member.classData.name;
      const newName = performUpgrade(member, classRegistry);
      if (newName) {
        messages.push(`${member.name}'s ${oldName} became ${newName}!`);
      }
    }
  }
  return messages;
}
