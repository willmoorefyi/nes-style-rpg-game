import { BitmapText } from 'pixi.js';
import type { ItemData } from '../../types/index.js';
import type { Character } from '../../entities/Character.js';
import type { PortraitSource } from '../../rendering/ItemPortraits.js';
import { Window } from '../../ui/Window.js';
import { NES_FONT } from '../../ui/NESFont.js';
import { ItemDetailCard, CARD_LINE_STEP } from '../../ui/itemDetail/ItemDetailCard.js';
import { SHOP_CARD_CHARS } from '../../ui/itemDetail/itemDetailLines.js';
import { slotOf } from '../../entities/EquipmentRules.js';
import { compareEquip, hitsSuffix } from '../shopComparison.js';
import { FONT_SIZE } from '../../core/LayoutConstants.js';
import { DETAIL_RECT } from './shopLayout.js';

export { DETAIL_RECT, type ShopRect } from './shopLayout.js';
/** The height kept for an item's picture (pass ID). */
export const SHOP_IMAGE_HEIGHT = 190;
/** Between the card and the party's comparison rows. */
const PARTY_GAP = 8;

/**
 * The shop's detail panel: the item card (pass ID: the item's picture, the title, stats, effects and classes) and,
 * for gear, one comparison line per member (MS-5). The item's description is shown once, in the shop's help bar, not
 * here; an item that is not gear (a potion) shows its picture when it has one (pass IA), its title and kind.
 */
export class ShopDetailPanel {
  readonly window = new Window({ ...DETAIL_RECT });
  private readonly card: ItemDetailCard;
  private texts: BitmapText[] = [];

  constructor(portraits: PortraitSource) {
    this.window.visible = false;
    this.card = new ItemDetailCard({
      width: this.window.contentWidth, chars: SHOP_CARD_CHARS, imageHeight: SHOP_IMAGE_HEIGHT, portraits,
    });
    this.card.position.set(this.window.contentX, this.window.contentY);
    this.window.addChild(this.card);
  }

  get visible(): boolean { return this.window.visible; }
  set visible(v: boolean) { this.window.visible = v; }

  /** The party's comparison lines (one per member), with their top y inside the panel. */
  get lines(): Array<{ text: string; y: number }> {
    return this.texts.map((t) => ({ text: t.text, y: t.position.y }));
  }
  /** The card's text lines, with their top y inside the panel. */
  get cardLines(): Array<{ text: string; y: number }> {
    return this.card.lines.map((l) => ({ text: l.text, y: l.y + this.card.position.y }));
  }
  /** The item id whose picture is drawn, or null. */
  get cardImage(): string | null { return this.card.imageId; }
  /** The picture's rectangle inside the panel, or null. */
  get cardImageRect(): { x: number; y: number; width: number; height: number } | null {
    const r = this.card.imageRect;
    return r ? { ...r, x: r.x + this.card.position.x, y: r.y + this.card.position.y } : null;
  }

  /** Clear the panel. */
  clear(): void {
    for (const t of this.texts) this.window.removeChild(t);
    this.texts = [];
    this.card.clear();
  }

  /** Draw `item`'s card and, for gear, `item` against each member of `party`. */
  show(item: ItemData | undefined, party: readonly Character[]): void {
    this.clear();
    if (!item) return;
    this.card.show(item);
    const slot = slotOf(item);
    if (!slot) return;

    const cx = this.window.contentX;
    let y = this.card.position.y + this.card.cardHeight + PARTY_GAP;
    // pass RE1: a party of five closes its lines up when the card leaves less than five full lines
    const room = this.window.contentY + this.window.contentHeight - y;
    const step = party.length > 4 ? Math.min(CARD_LINE_STEP, Math.floor(room / party.length)) : CARD_LINE_STEP;
    const addLine = (text: string, color: number = 0xffffff): void => {
      const bt = new BitmapText({ text, style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: color } });
      bt.position.set(cx, y);
      this.window.addChild(bt);
      this.texts.push(bt);
      y += step;
    };

    // One line per member: `NAME  ATK cur->new  +d` (MS-5), so four members fit the panel.
    const nameWidth = Math.max(0, ...party.map((c) => c.name.length));
    for (const char of party) {
      const name = char.name.padEnd(nameWidth);
      // same rule as EquipScene: members whose class can't use the item get no +/- value
      if (!char.canEquip(item)) {
        addLine(`${name}  n/a`, 0x808080);
        continue;
      }
      // the battle numbers with the item and without it (a Monk's bare hands can beat a weapon: negative)
      const cmp = compareEquip(char, item, slot);
      const diff = cmp.diff;
      const diffStr = diff > 0 ? `+${diff}` : `${diff}`;
      const diffColor = diff > 0 ? 0x00ff00 : diff < 0 ? 0xff0000 : 0xffffff;
      const now = `${cmp.now}${hitsSuffix(cmp, cmp.nowHits)}`;
      const next = `${cmp.next}${hitsSuffix(cmp, cmp.nextHits)}`;
      addLine(`${name}  ${cmp.label} ${now}->${next}  ${diffStr}`, diffColor);
    }
  }
}
