/**
 * Pass IA (item art; docs/agents/item-art.md): the pictures of the item card and of the Item menu
 * (assets/sprites/item-portraits-<n>.png and item-portraits.json, built by gen/item_portrait.py). The index is small:
 * a shop or the Item menu fetches it on entering, so a card knows which items have a picture before it is shown and
 * nothing moves later. A page is loaded only when a picture on it is first needed. A page holds frames of one scale
 * mode: `px` (hard-edged art at one px per art px, nearest) or `soft` (renders at source size, linear). A load that
 * fails logs one console.error; `has` then answers false (the index) or `frame` null (a page): no picture is shown.
 */
import { Assets, Rectangle, Texture } from 'pixi.js';
import { fetchJson } from './fetchJson.js';
import type { PortraitMode, PortraitSize } from '../ui/itemDetail/portraitScale.js';

const META = 'assets/sprites/item-portraits.json';
const DIR = 'assets/sprites';

export interface PortraitFrameMeta {
  /** Index into `pages`. */
  page: number;
  mode: PortraitMode;
  /** `shape`: cut from a battle weapon shape; `art`: the item's own card-only picture. */
  src: 'shape' | 'art';
  x: number; y: number; w: number; h: number; artPx: number;
}
export interface PortraitMeta { version: number; pages: string[]; frames: Record<string, PortraitFrameMeta> }
export interface PortraitFrame extends PortraitSize { texture: Texture }

/** What the card needs of the loader (scene tests pass a stub, so nothing is fetched in node). */
export interface PortraitSource {
  /** Fetch the index (once); resolves when it is known or has failed. */
  loadIndex(): Promise<void>;
  /** Whether item `id` has a picture (false until the index is loaded, and when it failed). */
  has(id: string): boolean;
  /** Load the page that holds `id`'s picture (the index first when needed). */
  load(id: string): Promise<void>;
  /** The picture of item `id`, or null (its page is not loaded or failed, or it has none). */
  frame(id: string): PortraitFrame | null;
}

export class ItemPortraits implements PortraitSource {
  private meta: PortraitMeta | null = null;
  private indexFailed = false;
  private indexLoading: Promise<void> | null = null;
  private pages = new Map<number, Texture>();
  private pageLoading = new Map<number, Promise<void>>();
  private pageFailed = new Set<number>();
  private cache = new Map<string, PortraitFrame>();

  loadIndex(): Promise<void> {
    if (this.meta || this.indexFailed) return Promise.resolve();
    this.indexLoading ??= fetchJson<PortraitMeta>(META)
      .then((meta) => { this.meta = meta; })
      .catch((err: unknown) => {
        this.indexFailed = true;
        console.error('Item card: item-portraits.json failed to load; items are shown without a picture', err);
      })
      .finally(() => { this.indexLoading = null; });
    return this.indexLoading;
  }

  has(id: string): boolean { return !!this.meta?.frames[id]; }

  async load(id: string): Promise<void> {
    await this.loadIndex();
    const f = this.meta?.frames[id];
    if (!f || this.pages.has(f.page) || this.pageFailed.has(f.page)) return;
    let loading = this.pageLoading.get(f.page);
    if (!loading) {
      loading = this.fetchPage(f.page, f.mode).finally(() => { this.pageLoading.delete(f.page); });
      this.pageLoading.set(f.page, loading);
    }
    await loading;
  }

  private async fetchPage(page: number, mode: PortraitMode): Promise<void> {
    const file = this.meta?.pages[page];
    try {
      if (!file) throw new Error(`item-portraits.json names no page ${page}`);
      const texture = await Assets.load<Texture>(`${DIR}/${file}`);
      texture.source.scaleMode = mode === 'px' ? 'nearest' : 'linear';
      this.pages.set(page, texture);
    } catch (err) {
      this.pageFailed.add(page);
      console.error(`Item card: picture page ${file ?? page} failed to load; its items are shown without a picture`, err);
    }
  }

  frame(id: string): PortraitFrame | null {
    const f = this.meta?.frames[id];
    const page = f ? this.pages.get(f.page) : undefined;
    if (!f || !page) return null;
    let hit = this.cache.get(id);
    if (!hit) {
      const texture = new Texture({ source: page.source, frame: new Rectangle(f.x, f.y, f.w, f.h) });
      hit = { texture, mode: f.mode, w: f.w, h: f.h, artPx: f.artPx };
      this.cache.set(id, hit);
    }
    return hit;
  }
}

export const itemPortraits = new ItemPortraits();
