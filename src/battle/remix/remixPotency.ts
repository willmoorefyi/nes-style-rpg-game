/**
 * The tomes' trait (docs/REMIX_GEAR_PLAN.md 15): a worn piece's `potency` makes the wearer's own damage and heal
 * spells that many percent stronger. A cast from a worn item is the item's, not the wearer's: it gains nothing.
 */
import type { ItemData } from '../../types/index.js';
import type { EquipmentSlot } from '../../types/index.js';

const SLOTS: EquipmentSlot[] = ['weapon', 'armor', 'shield', 'helmet', 'hands'];
type Wearer = { getEquipped(slot: EquipmentSlot): ItemData | null };

/** The factor on the wearer's spells: 1 + the worn pieces' `potency` / 100 (1 with none). */
export function spellPotency(caster: Wearer | undefined, viaItem?: string): number {
  if (!caster || viaItem) return 1;
  let pct = 0;
  for (const slot of SLOTS) pct += caster.getEquipped(slot)?.potency ?? 0;
  return 1 + pct / 100;
}

/** A rolled amount under the factor: untouched at 1; a hit that dealt something still deals at least 1. */
export function underPotency(amount: number, factor: number): number {
  return factor === 1 || amount <= 0 ? amount : Math.max(1, Math.floor(amount * Math.round(factor * 100) / 100));
}
