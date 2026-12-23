/**
 * Pass RG (docs/REMIX_GEAR_PLAN.md): the draft Remix gear records (assets/data/remix/items.yaml), loaded on demand
 * for previews only (`&weapon=<id>` with a Remix weapon). They are not in ItemRegistry: no shop, chest or save can
 * hold one until Remix mode has its own item table. A record is completed with the fields a draft does not carry
 * (no price, usable by nobody) and validated as an item; one whose family the engine does not know yet is left out.
 */
import { AssetLoader } from '../core/AssetLoader.js';
import { validateItemData } from '../core/schemaValidationItems.js';
import type { ItemData } from '../types/index.js';

const PATH = 'assets/data/remix/items.yaml';

export class RemixGear {
  private static items = new Map<string, ItemData>();
  private static loading: Promise<void> | null = null;

  /** Install records (the loader, and tests); returns the ids left out. */
  static install(records: unknown[]): string[] {
    const out: string[] = [];
    for (const r of records) {
      const rec = r as Record<string, unknown>;
      try {
        const item = validateItemData({ price: 0, usableBy: [], stats: {}, ...rec });
        this.items.set(item.id, item);
      } catch (err) {
        out.push(`${String(rec?.id)} (${(err as Error).message})`);
      }
    }
    return out;
  }

  static load(assets: Pick<AssetLoader, 'loadYaml'> = new AssetLoader()): Promise<void> {
    this.loading ??= assets.loadYaml<unknown[]>(PATH).then((d) => {
      const out = this.install(Array.isArray(d) ? d : []);
      if (out.length) console.info(`Remix gear: ${out.length} draft records not loaded (family not in the engine yet)`);
    }).catch((err) => {
      console.error('Remix gear: remix/items.yaml failed to load; a Remix weapon preview shows bare hands', err);
    });
    return this.loading;
  }

  static get(id: string): ItemData | undefined { return this.items.get(id); }

  /** Every loaded record, in the file's order (pass RA: the preview's first weapon of a family). */
  static all(): ItemData[] { return [...this.items.values()]; }

  static reset(): void {
    this.items.clear();
    this.loading = null;
  }
}
