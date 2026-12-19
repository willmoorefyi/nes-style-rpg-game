/**
 * Pass ID (the item detail view, 2026-12-18): the weapon pictures of the item card
 * (assets/sprites/weapon-portraits-{px,soft}.png and weapon-portraits.json, built by gen/weapon_portrait.py), loaded
 * on the first card that needs one, not at the title. Two pages because a texture has one scale mode: `px` (hard-edged
 * art at one px per art px, nearest) and `soft` (renders at source size, linear). A load that fails logs one
 * console.error and `frame` answers null: the card is shown without a picture.
 */
import { Assets, Rectangle, Texture } from 'pixi.js';
import { fetchJson } from './fetchJson.js';
import type { PortraitSize } from '../ui/itemDetail/portraitScale.js';

const META = 'assets/sprites/weapon-portraits.json';
const DIR = 'assets/sprites';

export type PortraitPage = 'px' | 'soft';
export interface PortraitFrameMeta { page: PortraitPage; x: number; y: number; w: number; h: number; artPx: number }
export interface PortraitMeta { version: number; pages: Record<PortraitPage, string>; frames: Record<string, PortraitFrameMeta> }
export interface PortraitFrame extends PortraitSize { texture: Texture }

/** What the card needs of the loader (scene tests pass a stub, so nothing is fetched in node). */
export interface PortraitSource {
  load(): Promise<void>;
  /** The picture of weapon `id`, or null (not loaded, the load failed, or no such frame). */
  frame(id: string): PortraitFrame | null;
}

export class WeaponPortraits implements PortraitSource {
  private meta: PortraitMeta | null = null;
  private pages: Partial<Record<PortraitPage, Texture>> = {};
  private failed = false;
  private loading: Promise<void> | null = null;
  private cache = new Map<string, PortraitFrame>();

  get isLoaded(): boolean { return !!this.meta || this.failed; }

  load(): Promise<void> {
    if (this.isLoaded) return Promise.resolve();
    this.loading ??= this.fetchAll().finally(() => { this.loading = null; });
    return this.loading;
  }

  private async fetchAll(): Promise<void> {
    try {
      const meta = await fetchJson<PortraitMeta>(META);
      const [px, soft] = await Promise.all([
        Assets.load<Texture>(`${DIR}/${meta.pages.px}`), Assets.load<Texture>(`${DIR}/${meta.pages.soft}`),
      ]);
      px.source.scaleMode = 'nearest';
      soft.source.scaleMode = 'linear';
      this.pages = { px, soft };
      this.meta = meta;
    } catch (err) {
      this.failed = true;
      console.error('Item card: weapon-portraits.json failed to load; weapon cards are shown without a picture', err);
    }
  }

  frame(id: string): PortraitFrame | null {
    const f = this.meta?.frames[id];
    const page = f ? this.pages[f.page] : undefined;
    if (!f || !page) return null;
    let hit = this.cache.get(id);
    if (!hit) {
      const texture = new Texture({ source: page.source, frame: new Rectangle(f.x, f.y, f.w, f.h) });
      hit = { texture, page: f.page, w: f.w, h: f.h, artPx: f.artPx };
      this.cache.set(id, hit);
    }
    return hit;
  }
}

export const weaponPortraits = new WeaponPortraits();
