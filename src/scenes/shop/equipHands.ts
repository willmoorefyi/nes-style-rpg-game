/**
 * Which hand a bought or picked piece goes to (Remix, the off-hand slot's follow-up to task T2). A two-weapon class
 * (the barbarian line, the blade dancer, the sky captain) holds a second weapon in the shield slot, so the shop's
 * "Equip it now?" and the Item menu's quick equip offer both hands once the main hand is filled. Every other class,
 * and Classic (whose records carry no `offhandFamilies`), has the one slot of `slotOf`.
 */
import type { EquipmentSlot, ItemData } from '../../types/index.js';
import type { Character } from '../../entities/Character.js';
import { OFFHAND_SLOT, slotOf } from '../../entities/EquipmentRules.js';
import { compareEquip, type EquipComparison } from '../shopComparison.js';
import { slotLabel } from '../../ui/labels.js';

export const WHICH_HAND_TITLE = 'Which hand?';
export const MAIN_HAND = 'Main hand';
export const HAND_BACK = 'Back';

type Member = Pick<Character, 'canEquipIn' | 'getEquipped'>;

/**
 * The slots `c` can take `item` in now, the item's own slot first: the slot fits and does not already hold one. The
 * off hand is offered only for a weapon the class holds there, and only once the main hand is filled.
 */
export function handsFor(c: Member, item: ItemData): EquipmentSlot[] {
  const slot = slotOf(item);
  if (!slot || !c.canEquipIn(slot, item)) return [];
  const hands: EquipmentSlot[] = [];
  if (c.getEquipped(slot)?.id !== item.id) hands.push(slot);
  const offhand = slot === 'weapon' && c.getEquipped('weapon') !== null && c.canEquipIn(OFFHAND_SLOT, item);
  if (offhand && c.getEquipped(OFFHAND_SLOT)?.id !== item.id) hands.push(OFFHAND_SLOT);
  return hands;
}

/** The signed change shown at the end of a row: "+4", "-4", "0" (as the comparison panel). */
export function signedDiff(diff: number): string {
  return diff > 0 ? `+${diff}` : diff < 0 ? `${diff}` : '0';
}

/** A comparison as a row's text: `ATK 5→9  +4`, and ` DEF -4` when the off hand gives up a shield for the weapon. */
export function comparisonText(cmp: EquipComparison): string {
  const lost = cmp.defDiff ? `  DEF ${signedDiff(cmp.defDiff)}` : '';
  return `${cmp.label} ${cmp.now}→${cmp.next}  ${signedDiff(cmp.diff)}${lost}`;
}

/** The hand's name on its row: "Main hand", or the member's name for the shield slot ("Off hand"). */
export function handName(c: Character, slot: EquipmentSlot): string {
  return slot === OFFHAND_SLOT ? slotLabel(c.classData, slot) : MAIN_HAND;
}

/** The rows of the hand step: one per hand with its own comparison, padded to line up. */
export function handRows(c: Character, item: ItemData, hands: readonly EquipmentSlot[]): string[] {
  const width = Math.max(0, ...hands.map((h) => handName(c, h).length));
  return hands.map((h) => `${handName(c, h).padEnd(width)}  ${comparisonText(compareEquip(c, item, h))}`);
}

/**
 * Where the hand step's cursor starts: the main hand when it gains, else an empty off hand (nothing is given up),
 * else "Back" (the row after the hands), so mashing confirm never downgrades anyone.
 */
export function bestHandIndex(c: Character, item: ItemData, hands: readonly EquipmentSlot[]): number {
  if (compareEquip(c, item, hands[0]).diff > 0) return 0;
  const free = hands.findIndex((h) => h === OFFHAND_SLOT && c.getEquipped(h) === null);
  return free >= 0 ? free : hands.length;
}
