/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md E1, E9): the preview-only weapons of `assets/data/preview-weapons.yaml`, kept
 * apart from the item registry on purpose: nothing but the hero motion preview reads them, so Classic never sees a
 * weapon of a family it has no item for. Loaded when a debug scenario asks for `heroAnim: moves`.
 */
import type { DataLoader } from '../core/DataLoader.js';
import type { ItemData } from '../types/index.js';
import type { WeaponFamily } from '../types/weapons.js';

export const PREVIEW_WEAPONS_PATH = 'assets/data/preview-weapons.yaml';

let items: readonly ItemData[] = [];

export const PreviewWeapons = {
  async load(loader: Pick<DataLoader, 'loadPreviewWeapons'>): Promise<void> {
    items = await loader.loadPreviewWeapons(PREVIEW_WEAPONS_PATH);
  },
  /** Tests: install or clear the list. */
  set(list: readonly ItemData[]): void { items = list; },
  all(): readonly ItemData[] { return items; },
  /** The preview weapons of `families`, in the families' order. */
  ofFamilies(families: readonly WeaponFamily[]): ItemData[] {
    return families.flatMap((f) => items.filter((i) => i.family === f));
  },
};
