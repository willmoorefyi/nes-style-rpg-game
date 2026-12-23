/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md E1, E9): the weapons the hero motion preview adds to a class's own, kept apart
 * from the item registry on purpose: nothing but the preview reads them, so Classic never sees a weapon of a family
 * it has no item for. Loaded when a debug scenario asks for `heroAnim: moves`, a shown weapon or an off hand.
 * Since the merge with pass RG (2026-12-23) a family's preview weapon is its first Remix item
 * (`assets/data/remix/items.yaml`, drawn art); `assets/data/preview-weapons.yaml` keeps a stand-in only where the
 * real art cannot play the family's moves yet (none since pass RW, 2026-12-23: the file is an empty list).
 */
import type { DataLoader } from '../core/DataLoader.js';
import type { ItemData } from '../types/index.js';
import type { WeaponFamily } from '../types/weapons.js';
import { ItemRegistry } from './ItemRegistry.js';
import { RemixGear } from './RemixGear.js';

export const PREVIEW_WEAPONS_PATH = 'assets/data/preview-weapons.yaml';

let items: readonly ItemData[] = [];

/** The file's stand-ins, then the first Remix weapon (or off-hand piece with a family: an instrument, a tome, a fan, a
 *  tool, shown as the weapon) of every family that has neither a stand-in nor a Classic item. */
export function previewList(file: readonly ItemData[], remix: readonly ItemData[], classic: readonly ItemData[]): ItemData[] {
  const have = new Set([...file, ...classic].map((i) => i.family));
  const out = [...file];
  for (const w of remix) {
    if (!w.family || have.has(w.family)) continue;
    have.add(w.family);
    out.push(w.type === 'weapon' ? w : { ...w, type: 'weapon' });   // an off-hand piece a move is drawn for (pass RW `shownPiece`)
  }
  return out;
}

export const PreviewWeapons = {
  async load(loader: Pick<DataLoader, 'loadPreviewWeapons'>): Promise<void> {
    const file = await loader.loadPreviewWeapons(PREVIEW_WEAPONS_PATH);
    await RemixGear.load();       // a failure is logged there: the list is then the file's alone
    items = previewList(file, RemixGear.all(), ItemRegistry.getAllByType('weapon'));
  },
  /** Tests: install or clear the list. */
  set(list: readonly ItemData[]): void { items = list; },
  all(): readonly ItemData[] { return items; },
  /** The preview weapons of `families`, in the families' order. */
  ofFamilies(families: readonly WeaponFamily[]): ItemData[] {
    return families.flatMap((f) => items.filter((i) => i.family === f));
  },
};
