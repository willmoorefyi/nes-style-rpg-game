/** Save records (split out of types/index.ts by pass TD, docs/TECH_DEBT_PLAN.md W4; index.ts re-exports it). */
import type { EquipmentSlot } from './content.js';
import type { SaveDataQuestFields } from './quest.js';

export interface CharacterSaveData {
  name: string;
  classId: string;
  level: number;
  xp: number;
  currentHp: number;
  equipment: Partial<Record<EquipmentSlot, string | null>>;   // a save from before pass EQ has no `hands`
  spellCharges: number[];
  /** Remix: a mage's Magic Points (absent in Classic, and for a class with no pool). */
  mp?: number;
  learnedSpells: Array<{ spellId: string; level: number }>;
  statusEffects?: Array<{ effect: string; duration: number }>;
  /** Remix (step B4): the row the player chose (absent: the class's default). */
  row?: 'front' | 'rear';
}

export interface SaveData extends SaveDataQuestFields {
  version: number;
  party: { members: CharacterSaveData[]; gold: number; fieldLeader?: number };   // fieldLeader: QOL leader
  inventory: Array<{ itemId: string; quantity: number }>;
  flags: Record<string, boolean | number | string>;
  currentMap: string;
  playerPosition: { x: number; y: number };
  playTime: number;
  saveDate: string;
  slotId: number;
  /** Display name of the map at save time (S5); older saves fall back to a label made from `currentMap`. */
  location?: string;
  /** The playthrough's boosts (v3, src/core/Boosts.ts); older saves have none (the defaults). */
  boosts?: import('../core/Boosts.js').Boosts;
}
