/**
 * Pass ID (the item detail view, 2026-12-18): the Item menu's card. While the list has the focus and the cursor is on
 * a weapon or armour, it takes the place of the party rows in the right-hand window: the item card, then
 * `Can equip: <names>` (the members whose class can equip it, by `Character.canEquip`, so copy classes are right).
 */
import { BitmapText, Container } from 'pixi.js';
import type { ItemData } from '../../types/index.js';
import type { Character } from '../../entities/Character.js';
import type { PortraitSource } from '../../rendering/ItemPortraits.js';
import { CARD_LINE_STEP, ItemDetailCard } from '../../ui/itemDetail/ItemDetailCard.js';
import { MENU_CARD_CHARS } from '../../ui/itemDetail/itemDetailLines.js';
import { wrapText } from '../../ui/textUtils.js';
import { NES_FONT } from '../../ui/NESFont.js';
import { FONT_SIZE } from '../../core/LayoutConstants.js';

/** The height kept for a picture (the card's, and `ItemMenuPicture`'s on other rows). */
export const MENU_IMAGE_HEIGHT = 220;
const EQUIP_GAP = 8;

/** Whether `item` is shown as a card (gear) instead of the party rows. */
export function isGear(item: ItemData | undefined): boolean {
  return item?.type === 'weapon' || item?.type === 'armor';
}

/** `Can equip: A, B` for the members who can equip `item`, or `Can equip: no one`. */
export function canEquipText(item: ItemData, party: readonly Character[]): string {
  const names = party.filter((c) => c.canEquip(item)).map((c) => c.name);
  return `Can equip: ${names.length > 0 ? names.join(', ') : 'no one'}`;
}

export class ItemMenuCard extends Container {
  private readonly card: ItemDetailCard;
  private readonly equipText: BitmapText;

  /** `width`: the card's width in px (the party window's content, one cursor width in). */
  constructor(width: number, portraits: PortraitSource) {
    super();
    this.card = new ItemDetailCard({ width, chars: MENU_CARD_CHARS, imageHeight: MENU_IMAGE_HEIGHT, portraits });
    this.equipText = new BitmapText({ text: '', style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: 0xffffff } });
    this.addChild(this.card, this.equipText);
    this.visible = false;
  }

  /** The card's text lines with their top y inside the card, or [] while it is hidden. */
  get lines(): Array<{ text: string; y: number }> { return this.visible ? this.card.lines : []; }
  /** The item id whose picture is drawn, or null. */
  get imageId(): string | null { return this.visible ? this.card.imageId : null; }
  /** The `Can equip: ...` line, or '' while the card is hidden. */
  get canEquipLine(): string { return this.visible ? this.equipText.text : ''; }
  /** The top y of the `Can equip` line inside the card. */
  get canEquipY(): number { return this.equipText.position.y; }
  /** The y just under the `Can equip` line (its last wrapped line) inside the card; 0 while hidden. */
  get bottom(): number {
    return this.visible ? this.canEquipY + this.equipText.text.split('\n').length * CARD_LINE_STEP : 0;
  }

  /** Show `item`'s card for `party`, or hide it (`item` undefined or not gear). */
  show(item: ItemData | undefined, party: readonly Character[]): void {
    this.visible = isGear(item);
    if (!item || !this.visible) {
      this.card.clear();
      this.equipText.text = '';
      return;
    }
    this.card.show(item);
    this.equipText.text = wrapText(canEquipText(item, party), MENU_CARD_CHARS);
    this.equipText.position.set(0, this.card.cardHeight + EQUIP_GAP);
  }
}
