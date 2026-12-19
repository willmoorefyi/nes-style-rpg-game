/**
 * Pass IA (item art; docs/agents/item-art.md): the Item menu's picture on a consumable or key-item row. The party
 * rows stay; the picture is drawn in the lower part of the party window, bottom-aligned in an area as wide as the
 * item card and MENU_IMAGE_HEIGHT tall, and is kept while a target is chosen and while Tent / Cabin ask to confirm.
 * A gear row shows the item card instead (`ItemMenuCard`), which has its own picture. An item without a frame in
 * the picture index shows nothing.
 */
import { Container, Sprite } from 'pixi.js';
import type { ItemData } from '../../types/index.js';
import type { PortraitFrame, PortraitSource } from '../../rendering/ItemPortraits.js';
import { portraitScale } from '../../ui/itemDetail/portraitScale.js';
import { MENU_IMAGE_HEIGHT } from './ItemMenuCard.js';

export interface PictureRect { x: number; y: number; width: number; height: number }

export class ItemMenuPicture extends Container {
  private sprite?: Sprite;
  private itemId = '';
  private shown: string | null = null;
  private drawn: PictureRect | null = null;

  /** `width`: the area's width in px; the view's origin is the area's top left. */
  constructor(private readonly areaWidth: number, private readonly portraits: PortraitSource) {
    super();
  }

  /** The item id whose picture is drawn, or null. */
  get imageId(): string | null { return this.shown; }
  /** The picture's rectangle as drawn, in the parent's (the party window's) px, or null. */
  get imageRect(): PictureRect | null { return this.drawn ? { ...this.drawn } : null; }

  /** Show `item`'s picture, or nothing (`item` undefined, or it has no picture). */
  show(item: ItemData | undefined): void {
    const id = item && this.portraits.has(item.id) ? item.id : '';
    if (id === this.itemId) return;
    this.clear();
    this.itemId = id;
    if (!id) return;
    const ready = this.portraits.frame(id);
    if (ready) { this.draw(id, ready); return; }
    this.portraits.load(id).then(() => {
      if (this.itemId !== id || this.shown) return;   // the cursor moved on while the page loaded
      const frame = this.portraits.frame(id);
      if (frame) this.draw(id, frame);
    }).catch((err: unknown) => {
      console.error(`Item menu: the picture of ${id} failed to load; the row is shown without it`, err);
    });
  }

  private clear(): void {
    if (this.sprite) this.removeChild(this.sprite);
    this.sprite = undefined;
    this.shown = null;
    this.drawn = null;
  }

  private draw(id: string, frame: PortraitFrame): void {
    const scale = portraitScale(frame, this.areaWidth, MENU_IMAGE_HEIGHT);
    const sprite = new Sprite(frame.texture);
    sprite.scale.set(scale);
    sprite.position.set(Math.round((this.areaWidth - frame.w * scale) / 2), Math.round(MENU_IMAGE_HEIGHT - frame.h * scale));
    this.sprite = this.addChild(sprite);
    this.shown = id;
    this.drawn = { x: this.position.x + sprite.position.x, y: this.position.y + sprite.position.y, width: frame.w * scale, height: frame.h * scale };
  }
}
