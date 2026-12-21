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
    return this.items.get(id) ?? this.overlay?.get(id);
  }

  static getAllByType(type: ItemType): ItemData[] {
    return [...this.items.values(), ...(this.overlay?.values() ?? [])].filter(item => item.type === type);
  }

  static reset(): void {
    this.overlay = null;
    this.items.clear();
    this.initialized = false;
  }
}