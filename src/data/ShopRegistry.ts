import type { DataLoader } from '../core/DataLoader.js';
import type { ShopData } from '../types/index.js';

export class ShopRegistry {
  private static shops: Map<string, ShopData> = new Map();
  private static overlay: Map<string, ShopData> | null = null;
  private static initialized = false;

  static async init(loader: DataLoader): Promise<void> {
    if (this.initialized) return;
    const data = await loader.loadShops('assets/data/shops.yaml');
    for (const shop of data) {
      this.shops.set(shop.id, shop);
    }
    this.initialized = true;
  }

  /** Pass RP: the Remix shop records, each replacing the classic shop of its id while the game mode is remix. */
  static setOverlay(shops: Map<string, ShopData> | null): void {
    this.overlay = shops;
  }

  static getShop(id: string): ShopData | undefined {
    return this.overlay?.get(id) ?? this.shops.get(id);
  }

  static reset(): void {
    this.overlay = null;
    this.shops.clear();
    this.initialized = false;
  }
}
