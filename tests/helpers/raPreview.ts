/**
 * Pass RA: the hero motion preview's weapon list as the game builds it (src/data/PreviewWeapons.ts `previewList`):
 * the stand-ins of assets/data/preview-weapons.yaml, then the first Remix weapon of every family with no Classic item.
 */
import { readFileSync } from 'fs';
import { parse } from 'yaml';
import { validatePreviewWeapons } from '../../src/core/schemaValidationPreviewWeapons.js';
import { validateItemData } from '../../src/core/schemaValidationItems.js';
import { previewList } from '../../src/data/PreviewWeapons.js';
import type { ItemData } from '../../src/types/index.js';

const yaml = (path: string): unknown[] => parse(readFileSync(path, 'utf-8')) as unknown[];

export const REMIX_WEAPONS: ItemData[] = yaml('assets/data/remix/items.yaml')
  .map((r) => validateItemData({ price: 0, usableBy: [], stats: {}, ...(r as object) })).filter((i) => i.type === 'weapon' || !!i.family);
export const PREVIEW: ItemData[] = previewList(validatePreviewWeapons(yaml('assets/data/preview-weapons.yaml')), REMIX_WEAPONS,
  yaml('assets/data/items.yaml').map((r) => validateItemData(r)).filter((i) => i.type === 'weapon'));
