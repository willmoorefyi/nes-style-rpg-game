/**
 * Pass ID (the item detail view, 2026-12-18): the item card of the shop's detail panel and the Item menu: the item's
 * picture, then the title, the stats, the effects and the classes (`itemDetailLines`). Pass IA: any item with a frame
 * in the picture index has a picture; the area is decided from the index (`portraits.has`, which the scene fetched
 * on entering) and kept whether the page is loading, loaded or failed, so nothing moves when the load ends. An item
 * without a frame has no picture and no area.
 */
import { BitmapText, Container, Sprite } from 'pixi.js';
import type { ItemData } from '../../types/index.js';
import type { PortraitFrame, PortraitSource } from '../../rendering/ItemPortraits.js';
import { NES_FONT } from '../NESFont.js';
import { FONT_SIZE } from '../../core/LayoutConstants.js';
import { detailText, gameLookups, itemDetailLines, type DetailLookups } from './itemDetailLines.js';
import { portraitScale } from './portraitScale.js';

export const CARD_LINE_STEP = FONT_SIZE + 8;
/** Between the picture and the title. */
const IMAGE_GAP = 8;

export interface ItemDetailCardOptions {
  /** The card's width in px (the picture is centred in it) and in characters (the text wraps to it). */
  width: number;
  chars: number;
  /** The height kept for the picture of an item that has one. */
  imageHeight: number;
  portraits: PortraitSource;
  lookups?: () => DetailLookups;
}

export class ItemDetailCard extends Container {
  private texts: BitmapText[] = [];
  private sprite?: Sprite;
  private itemId = '';
  private shownImage: string | null = null;
  private used = 0;
  private drawn: { x: number; y: number; width: number; height: number } | null = null;

  constructor(private readonly options: ItemDetailCardOptions) {
    super();
  }

  /** The text lines with their top y inside the card. */
  get lines(): Array<{ text: string; y: number }> { return this.texts.map((t) => ({ text: t.text, y: t.position.y })); }
  /** The item id whose picture is drawn, or null (no picture: none in the index, still loading, or the load failed). */
  get imageId(): string | null { return this.shownImage; }
  /** The picture's rectangle inside the card as drawn, or null. */
  get imageRect(): { x: number; y: number; width: number; height: number } | null {
    return this.drawn ? { ...this.drawn } : null;
  }
  /** The picture's scale as drawn, or 0. */
  get imageScale(): number { return this.sprite?.scale.x ?? 0; }
  /** The card's height: the picture area (an item with a picture) and the text lines. */
  get cardHeight(): number { return this.used; }

  clear(): void {
    for (const t of this.texts) this.removeChild(t);
    this.texts = [];
    if (this.sprite) this.removeChild(this.sprite);
    this.sprite = undefined;
    this.itemId = '';
    this.shownImage = null;
    this.drawn = null;
    this.used = 0;
  }

  /** Show `item` (undefined clears the card). */
  show(item: ItemData | undefined): void {
    this.clear();
    if (!item) return;
    this.itemId = item.id;
    const pictured = this.options.portraits.has(item.id);
    let y = pictured ? this.options.imageHeight + IMAGE_GAP : 0;
    const detail = itemDetailLines(item, (this.options.lookups ?? gameLookups)(), this.options.chars);
    for (const text of detailText(detail)) {
      const bt = new BitmapText({ text, style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: 0xffffff } });
      bt.position.set(0, y);
      this.texts.push(this.addChild(bt));
      y += CARD_LINE_STEP;
    }
    this.used = y;
    if (pictured) this.loadImage(item.id);
  }

  private loadImage(id: string): void {
    const { portraits } = this.options;
    const ready = portraits.frame(id);
    if (ready) { this.draw(id, ready); return; }
    portraits.load(id).then(() => {
      if (this.itemId !== id) return;   // the cursor moved on while the page loaded
      const frame = portraits.frame(id);
      if (frame) this.draw(id, frame);
    }).catch((err: unknown) => {
      console.error(`Item card: the picture of ${id} failed to load; the card is shown without it`, err);
    });
  }

  private draw(id: string, frame: PortraitFrame): void {
    const { width, imageHeight } = this.options;
    const scale = portraitScale(frame, width, imageHeight);
    const sprite = new Sprite(frame.texture);
    sprite.scale.set(scale);
    sprite.position.set(Math.round((width - frame.w * scale) / 2), Math.round((imageHeight - frame.h * scale) / 2));
    this.sprite = this.addChildAt(sprite, 0);
    this.shownImage = id;
    this.drawn = { x: sprite.position.x, y: sprite.position.y, width: frame.w * scale, height: frame.h * scale };
  }
}
