/** The content records of classes, items and shops (split out of types/index.ts by pass TD, docs/TECH_DEBT_PLAN.md W4; index.ts re-exports it). */
import type { ClassicClassFields } from './classic.js';
import type { RemixItemFields, RemixShopFields } from './quest.js';

export interface StatBlock {
  hp: number;
  strength: number;
  agility: number;
  intelligence: number;
  vitality: number;
  luck: number;
}

export interface CharacterClassData extends ClassicClassFields {
  id: string;
  name: string;
  /** Short label for tight UI (the party-creation slot strip), e.g. WAR, WHM; missing means the full name. */
  abbr?: string;
  baseStats: StatBlock;
  statGrowth: StatBlock;
  usableEquipment: string[];
  spellLevels: { white: number; black: number };
  upgradeFrom?: string;
  /** The classic class this one is an exact copy of; the pick screen says "Plays as" its name. */
  copyOf?: string;
  /** The original's hit%: `base + growth * (level - 1)` (plus the weapon's `hit`); missing means 0. */
  hitPercent?: ClassGrowth;
  /** Magic defence against enemy spells: `base + growth * (level - 1)`; missing means 0. */
  magicDefense?: ClassGrowth;
  /** Spell-charge step breakpoints `[[level, [l1..l8]], ...]` (read by the charge rules; missing means none). */
  spellCharges?: Array<[number, number[]]>;
  /** Remix copies of the mage classes only (docs/REMIX_ABILITIES_PLAN.md 4): a pool of points in place of charges. */
  mp?: MagicPoolRule;
  /**
   * The original's Black Belt / Master rules: unarmed attack ⌊STR/2⌋ + 2 × level with double hits, and absorb at least the
   * level without body armour. Missing means false.
   */
  unarmedMartial?: boolean;
}

/** A per-level class number: `base + growth * (level - 1)`. */
export interface ClassGrowth {
  base: number;
  growth: number;
}


export type ItemType = 'weapon' | 'armor' | 'consumable' | 'key';

export interface ItemData extends RemixItemFields {
  id: string;
  name: string;
  type: ItemType;
  stats: Partial<StatBlock> & { attack?: number; defense?: number };
  price: number;
  usableBy: string[];
  slot?: EquipmentSlot;
  /** The original's "strong against" an enemy family (or `all`), or `element` vs a weakness: attack +4, hit% +40 (EQ 7.1). */
  bonusVsFamily?: string;
  element?: string;
  battleSpell?: string;   // a spell the worn item casts from the battle Item command, free (EQ 7.3)
  resist?: string[];   // elements / protection categories the worn item resists (EQ 7.2)
  /** Weapon hit% bonus (the original); missing means 0. */
  hit?: number;
  /** Weapon critical chance out of 200; missing means 0. */
  crit?: number;
  family?: import('./weapons.js').WeaponFamily;   // pass HW: a weapon's family (its look and attack motion)
  /** Armour weight, subtracted from evade; missing means 0. */
  weight?: number;
  /** One-line help text for menus and shops (what the item does). */
  description?: string;
  /** The plural name when the English rule gets it wrong ("Small Knives"); see `pluralName`. */
  plural?: string;
  /** Confirm question asked before a party item (Tent, Cabin) is used; missing means "Use <name>?". */
  prompt?: string;
}

/** The shop kinds, in the order the validator's message lists them. */
export const SHOP_TYPES = ['weapon', 'armor', 'item', 'magic', 'inn'] as const;
export type ShopType = (typeof SHOP_TYPES)[number];

export interface ShopData extends RemixShopFields {
  id: string;
  type: ShopType;
  name: string;
  inventory: string[];
  innPrice?: number;
  closed?: boolean;   // a shop the original lacks (EQ D-EQ8): its keeper stays, it sells nothing and never opens
}


export type EquipmentSlot = 'weapon' | 'armor' | 'shield' | 'helmet' | 'hands';   // hands: the original's glove slot (pass EQ)

/** A class's pool (entities/magicPool.ts): `base + perLevel x (level - 1) + floor(intelligence / intDiv)` points
 *  (`intDiv` 0: no intelligence term); a spell of level L costs `costs[L - 1]`. */
export interface MagicPoolRule { name?: string; base: number; perLevel: number; intDiv: number; costs: number[] }
