/**
 * Validator of `assets/data/preview-weapons.yaml` (pass RA, docs/REMIX_ATTACK_PLAN.md E1): a list of preview-only
 * weapons. Each is an items.yaml record (`validateItemData`) that is a weapon with a family, an id starting with
 * `preview_` (so it can never be mistaken for, or collide with, a Classic item), and an empty `usableBy` (no class
 * equips one: only the hero motion preview holds it). No id twice.
 */
import { ValidationError } from './schemaValidation.js';
import { validateItemData } from './schemaValidationItems.js';
import type { ItemData } from '../types/index.js';

export const PREVIEW_PREFIX = 'preview_';

export function validatePreviewWeapons(data: unknown): ItemData[] {
  if (!Array.isArray(data)) throw new ValidationError('preview-weapons: expected a list of weapons');
  const seen = new Set<string>();
  return data.map((raw, i) => {
    let item: ItemData;
    try {
      item = validateItemData(raw);
    } catch (e) {
      throw new ValidationError(`preview-weapons[${i}]: ${(e as Error).message}`);
    }
    const at = `preview-weapons[${i}] (${item.id})`;
    if (!item.id.startsWith(PREVIEW_PREFIX) || item.id.length === PREVIEW_PREFIX.length) {
      throw new ValidationError(`${at}: a preview weapon's id starts with ${PREVIEW_PREFIX}`);
    }
    if (seen.has(item.id)) throw new ValidationError(`${at}: listed twice`);
    seen.add(item.id);
    if (item.type !== 'weapon' || item.family === undefined) throw new ValidationError(`${at}: expected a weapon with a family`);
    if (item.usableBy.length > 0) throw new ValidationError(`${at}: usableBy must be empty (no class equips a preview weapon)`);
    return item;
  });
}
