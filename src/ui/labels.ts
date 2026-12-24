import type { EquipmentSlot } from '../types/index.js';

/** Display names of the equipment slots (Status and Equip screens). */
export const SLOT_LABELS: Readonly<Record<EquipmentSlot, string>> = {
  weapon: 'Weapon',
  armor: 'Body',
  shield: 'Shield',
  helmet: 'Helmet',
  hands: 'Hands',
};

/** A slot's name for a member: a two-weapon class's shield slot is its off hand (Remix, task T2). */
export function slotLabel(c: { offhandFamilies?: unknown }, slot: EquipmentSlot): string {
  return slot === 'shield' && c.offhandFamilies ? 'Off hand' : SLOT_LABELS[slot];
}
