import type { DataLoader } from '../core/DataLoader.js';
import type { ItemData, ItemType } from '../types/index.js';

export class ItemRegistry {
  private static items: Map<string, ItemData> = new Map();
  private static overlay: Map<string, ItemData> | null = null;
  private static initialized = false;

  static async init(loader: DataLoader): Promise<void> {
    if (this.initialized) return;
    const data = await loader.loadItems('assets/data/items.yaml');
    for (const item of data) {
      this.items.set(item.id, item);
    }
    this.initialized = true;
  }

  /** Pass RP: the Remix items, on top of the classic ones while the game mode is remix (null: classic only). */
  static setOverlay(items: Map<string, ItemData> | null): void {
    this.overlay = items;
  }

  static getItem(id: string): ItemData | undefined {
    return this.overlay?.get(id) ?? this.items.get(id);   // pass RP2: Remix also re-reads classic gear
  }

  static getAllByType(type: ItemType): ItemData[] {
    const classic = [...this.items.values()].map((item) => this.overlay?.get(item.id) ?? item);
    const added = [...(this.overlay?.values() ?? [])].filter((item) => !this.items.has(item.id));
    return [...classic, ...added].filter(item => item.type === type);
  }

  /** The classic records themselves, whatever the overlay (pass RP2: the Remix copies are built from them). */
  static classicItems(): ItemData[] {
    return [...this.items.values()];
  }

  static reset(): void {
    this.overlay = null;
    this.items.clear();
    this.initialized = false;
  }
}