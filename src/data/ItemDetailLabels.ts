import type { DataLoader } from '../core/DataLoader.js';

/** Pass ID: the item card's labels (assets/data/item-detail.yaml plus the bestiary's element / family / protection names). */
export interface ItemDetailLabelData {
  /** Equipment slot -> label ("Helmet"). */
  slots: Record<string, string>;
  /** Weapon family -> label ("Great Sword"). */
  weaponFamilies: Record<string, string>;
  /** The kind of an item that is not gear. */
  item: string;
  /** Element id -> label (bestiary.yaml). */
  elements: Record<string, string>;
  /** Enemy family id -> label (bestiary.yaml). */
  families: Record<string, string>;
  /** Protection category -> label (bestiary.yaml). */
  protections: Record<string, string>;
}

const EMPTY: ItemDetailLabelData = { slots: {}, weaponFamilies: {}, item: 'Item', elements: {}, families: {}, protections: {} };
const DETAIL_PATH = 'assets/data/item-detail.yaml';
const BESTIARY_PATH = 'assets/data/bestiary.yaml';

function record(raw: unknown, key: string, path: string): Record<string, string> {
  const out: Record<string, string> = {};
  if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) {
    console.error(`${path}: "${key}" must be a map of id -> label; the card shows ids instead`);
    return out;
  }
  for (const [id, label] of Object.entries(raw)) {
    if (typeof label === 'string' && label) out[id] = label;
    else console.error(`${path}: ${key}.${id} must be a non-empty string`);
  }
  return out;
}

/** item-detail.yaml's own keys, bad ones logged and left empty. */
export function validateItemDetail(raw: unknown, path: string): Pick<ItemDetailLabelData, 'slots' | 'weaponFamilies' | 'item'> {
  const d = (typeof raw === 'object' && raw !== null ? raw : {}) as Record<string, unknown>;
  const item = typeof d.item === 'string' && d.item ? d.item : EMPTY.item;
  if (item !== d.item) console.error(`${path}: "item" must be a non-empty string`);
  return { slots: record(d.slots, 'slots', path), weaponFamilies: record(d.weaponFamilies, 'weaponFamilies', path), item };
}

export class ItemDetailLabels {
  private static data: ItemDetailLabelData = EMPTY;
  private static initialized = false;

  /** A file that fails to load is logged; the card then shows the raw ids of what it could not name. */
  static async init(loader: Pick<DataLoader, 'loadItemDetail' | 'loadBestiary'>): Promise<void> {
    if (this.initialized) return;
    let own: Pick<ItemDetailLabelData, 'slots' | 'weaponFamilies' | 'item'> = EMPTY;
    let book: Pick<ItemDetailLabelData, 'elements' | 'families' | 'protections'> = EMPTY;
    try {
      own = await loader.loadItemDetail(DETAIL_PATH);
    } catch (err) {
      console.error(`Item card: ${DETAIL_PATH} failed to load; slots and weapon families show their ids`, err);
    }
    try {
      book = await loader.loadBestiary(BESTIARY_PATH);
    } catch (err) {
      console.error(`Item card: ${BESTIARY_PATH} failed to load; elements and families show their ids`, err);
    }
    this.set({ ...own, elements: book.elements, families: book.families, protections: book.protections });
  }

  static get(): ItemDetailLabelData { return this.data; }

  /** Tests: install labels directly. */
  static set(data: ItemDetailLabelData): void {
    this.data = data;
    this.initialized = true;
  }

  static reset(): void {
    this.data = EMPTY;
    this.initialized = false;
  }
}
