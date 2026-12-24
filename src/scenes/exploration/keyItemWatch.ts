/**
 * Music tranche 5 (docs/MUSIC_PLAN.md 10): noticing that the party has just received a key item, for its fanfare.
 * A key item reaches the bag by several routes (a chest, an NPC's gift or trade, a cutscene's `give_item`, a guarded
 * chest after its fight), so the field looks at the bag itself, once a frame, instead of hooking each route.
 */
import { ItemRegistry } from '../../data/ItemRegistry.js';
import type { Inventory } from '../../entities/Inventory.js';

/** The fanfare's track id (assets/data/audio-manifest.json), a one-shot. */
export const KEY_ITEM_JINGLE = 'keyitem';
/** How long the field's own track waits for it: the fanfare's 3.0 s and a breath (tests/data/musicTracks.test.ts). */
export const KEY_ITEM_JINGLE_MS = 3200;

export type Bag = Pick<Inventory, 'getAll'>;

export class KeyItemWatch {
  private bag: Bag | null = null;
  private held = new Set<string>();

  /**
   * True when `bag` holds a key item it did not hold at the last call. The first look at a bag only notes what it
   * holds: a new game and a load replace the bag (`Game.restoreState`), and neither is a pickup.
   */
  gained(bag: Bag): boolean {
    const now = new Set<string>();
    for (const e of bag.getAll()) if (ItemRegistry.getItem(e.itemId)?.type === 'key') now.add(e.itemId);
    let fresh = false;
    if (this.bag === bag) for (const id of now) fresh ||= !this.held.has(id);
    this.bag = bag;
    this.held = now;
    return fresh;
  }
}
