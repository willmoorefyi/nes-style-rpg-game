/**
 * Pass RP (docs/REMIX_PLACEMENT_PLAN.md): the Remix world, an overlay on the classic data read only while the game
 * mode is remix: the Remix items (real items: price, who may equip, hit and crit), the shop records, what the chests
 * hold and the monster drops. `load` reads the five files of assets/data/remix/ once; `apply` installs or clears the
 * overlays (sync, idempotent). No map, classic record or classic file changes.
 */
import type { AssetLoader } from '../../core/AssetLoader.js';
import { validateItemData } from '../../core/schemaValidationItems.js';
import { validateShopData } from '../../core/schemaValidation.js';
import { ItemRegistry } from '../ItemRegistry.js';
import { ShopRegistry } from '../ShopRegistry.js';
import { foundText } from '../../systems/pickupText.js';
import type { ItemData, MapNPC, ShopData } from '../../types/index.js';
import type { GameMode, RemixAccess, RemixAccessRow, RemixDrops, RemixTreasure } from '../../types/remix.js';

const DIR = 'assets/data/remix';

/** The raw files, as parsed. */
export interface RemixFiles {
  items: unknown[];
  access: RemixAccess;
  shops: unknown[];
  treasure: { chests: RemixTreasure };
  drops: RemixDrops;
}

/** The class ids a row of access.yaml names: both classes of its `lines`, the promoted class of its `promoted`. */
export function classesOf(row: RemixAccessRow | undefined, access: RemixAccess): string[] {
  if (!row) return [];
  if (row.all) return Object.values(access.lines).flat();
  const pair = (line: string): [string, string] => {
    const p = access.lines[line];
    if (!p) throw new Error(`remix/access.yaml: unknown line ${line}`);
    return p;
  };
  return [...(row.lines ?? []).flatMap(pair), ...(row.promoted ?? []).map((l) => pair(l)[1])];
}

/** A Remix record as a real item: who may equip it (by own class id), and a weapon's hit and crit, from access.yaml. */
export function remixItem(rec: Record<string, unknown>, access: RemixAccess): ItemData {
  const weapon = rec.type === 'weapon';
  const row = weapon ? access.families[String(rec.family)] : access.armour[String(rec.line)];
  if (!row) throw new Error(`remix item ${String(rec.id)}: no access row for ${String(weapon ? rec.family : rec.line)}`);
  return validateItemData({
    stats: {}, ...(weapon ? { hit: row.hit ?? 0, crit: row.crit ?? 0 } : {}), ...rec,
    usableBy: classesOf(row, access), ownClass: true,
  });
}

export class RemixWorld {
  private static items = new Map<string, ItemData>();
  private static shops = new Map<string, ShopData>();
  private static treasure: RemixTreasure = {};
  private static dropTable: RemixDrops | null = null;
  private static ready = false;
  private static current: GameMode = 'classic';

  /** True once the overlay files are installed (Remix can be chosen). */
  static get available(): boolean { return this.ready; }
  static get mode(): GameMode { return this.current; }

  /** Install parsed files (the loader, and tests). Throws on a bad record: Remix is then not available. */
  static install(files: RemixFiles): void {
    this.items = new Map(files.items.map((r) => {
      const item = remixItem(r as Record<string, unknown>, files.access);
      return [item.id, item];
    }));
    this.shops = new Map(files.shops.map((r) => {
      const shop = validateShopData(r);
      return [shop.id, shop];
    }));
    this.treasure = files.treasure.chests;
    this.dropTable = files.drops;
    this.ready = true;
  }

  static async load(assets: Pick<AssetLoader, 'loadYaml'>): Promise<void> {
    try {
      const [items, access, shops, treasure, drops] = await Promise.all([
        assets.loadYaml<unknown[]>(`${DIR}/items.yaml`), assets.loadYaml<RemixAccess>(`${DIR}/access.yaml`),
        assets.loadYaml<unknown[]>(`${DIR}/shops.yaml`), assets.loadYaml<{ chests: RemixTreasure }>(`${DIR}/treasure.yaml`),
        assets.loadYaml<RemixDrops>(`${DIR}/drops.yaml`),
      ]);
      this.install({ items, access, shops, treasure, drops });
    } catch (err) {
      this.ready = false;
      console.error('Remix world: the overlay files failed to load; Remix mode is not available', err);
    }
  }

  /** Put the overlays in for `mode` (remix: only when available; else the classic world). Returns the mode in force. */
  static apply(mode: GameMode): GameMode {
    const remix = mode === 'remix' && this.ready;
    if (mode === 'remix' && !remix) console.error('Remix world: not loaded; the game runs as Classic');
    ItemRegistry.setOverlay(remix ? this.items : null);
    ShopRegistry.setOverlay(remix ? this.shops : null);
    this.current = remix ? 'remix' : 'classic';
    return this.current;
  }

  /** The drop table in force (null in Classic). */
  static get drops(): RemixDrops | null { return this.current === 'remix' ? this.dropTable : null; }

  /** A map NPC as the Remix world has it (a new object when it differs): a chest's item with its found line, and the
   *  greeting of a keeper whose shop record has one. Classic: the NPC itself. */
  static npc(n: MapNPC): MapNPC {
    if (this.current !== 'remix') return n;
    const chest = n.chestFlag ? this.treasure[n.chestFlag] : undefined;
    if (chest && n.chestItem) return { ...n, chestItem: chest.item, dialog: [foundText(chest.item)] };
    const greeting = n.shopId ? this.shops.get(n.shopId)?.greeting : undefined;
    return greeting ? { ...n, dialog: greeting } : n;
  }

  static reset(): void {
    this.apply('classic');
    this.items = new Map();
    this.shops = new Map();
    this.treasure = {};
    this.dropTable = null;
    this.ready = false;
  }
}
