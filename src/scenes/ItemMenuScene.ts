import { Container, BitmapText } from 'pixi.js';
import type { Scene } from '../types/index.js';
import type { Game } from '../core/Game.js';
import type { ExplorationScene } from './ExplorationScene.js';
import { Window } from '../ui/Window.js';
import { Menu, type MenuItem } from '../ui/Menu.js';
import { HelpWindow } from '../ui/HelpWindow.js';
import { NES_FONT } from '../ui/NESFont.js';
import { ItemRegistry } from '../data/ItemRegistry.js';
import { ItemEffects } from '../systems/ItemEffects.js';
import { targetRows } from '../ui/partyTargetLabel.js';
import { initialItemTargetIndex } from '../entities/partyTargets.js';
import { FONT_SIZE, MENU_LINE_HEIGHT } from '../core/LayoutConstants.js';
import { itemPortraits, type PortraitSource } from '../rendering/ItemPortraits.js';
import { ItemMenuCard, MENU_IMAGE_HEIGHT, isGear } from './itemMenu/ItemMenuCard.js';
import { ItemMenuPicture, type PictureRect } from './itemMenu/ItemMenuPicture.js';

import { ItemMenuEquip, gearHelp, resultLineY } from './itemMenu/ItemMenuEquip.js';
import { ITEM_LIST_RECT, ITEM_PARTY_RECT, type ItemMenuRect } from './itemMenu/itemMenuLayout.js';

import { ItemMenuRest } from './itemMenu/ItemMenuRest.js';

export { ITEM_LIST_RECT, ITEM_PARTY_RECT, type ItemMenuRect } from './itemMenu/itemMenuLayout.js';
export { restPrompt } from './itemMenu/ItemMenuRest.js';

type Phase = 'selectItem' | 'selectTarget' | 'confirm' | 'equip';

export class ItemMenuScene implements Scene {
  readonly container = new Container();
  private readonly itemWindow = new Window({ ...ITEM_LIST_RECT });
  private readonly partyWindow = new Window({ ...ITEM_PARTY_RECT });
  private readonly descWindow = new HelpWindow();
  private readonly resultText: BitmapText;
  private readonly card: ItemMenuCard;
  private readonly picture: ItemMenuPicture;
  private itemMenu!: Menu;
  private targetMenu?: Menu;
  private partyRows: BitmapText[] = [];
  private phase: Phase = 'selectItem';
  private selectedItemId = '';
  private readonly rest = new ItemMenuRest(this.container);
  /** Quick equip: the "Equip on whom?" prompt under the card (its rows, rect and cursor), and whether the result line is its result. */
  readonly equipPrompt = new ItemMenuEquip(this.container, ITEM_PARTY_RECT);
  private equipResult = false;

  /** `portraits`: the pictures of the item card and of the other rows (tests pass a stub). */
  constructor(private readonly game: Game, private readonly portraits: PortraitSource = itemPortraits) {
    // the card sits one cursor width in, lined up with the party rows
    this.card = new ItemMenuCard(this.partyWindow.contentWidth - MENU_LINE_HEIGHT, portraits);
    this.card.position.set(this.partyWindow.contentX + MENU_LINE_HEIGHT, this.partyWindow.contentY);
    // pass IA: a consumable's or key item's picture, bottom-aligned in the same window under the party rows
    this.picture = new ItemMenuPicture(this.partyWindow.contentWidth - MENU_LINE_HEIGHT, portraits);
    this.picture.position.set(this.card.position.x, this.partyWindow.contentY + this.partyWindow.contentHeight - MENU_IMAGE_HEIGHT);
    this.partyWindow.addChild(this.card, this.picture);
    this.resultText = new BitmapText({ text: '', style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: 0xffffff } });
    this.resultText.position.set(this.partyWindow.contentX, this.partyWindow.contentY + 5 * MENU_LINE_HEIGHT);
    this.partyWindow.addChild(this.resultText);
    this.container.addChild(this.itemWindow, this.partyWindow, this.descWindow);
  }

  enter(): void {
    this.phase = 'selectItem';
    this.rest.close();
    this.equipPrompt.close();
    this.resultText.text = '';
    this.showParty(false);
    this.buildItemMenu();
    this.portraits.loadIndex().then(() => { if (this.phase === 'selectItem') this.updateDescription(); })
      .catch((err: unknown) => console.error('Item menu: the row could not be refreshed after the picture index loaded', err));
  }

  /** The help bar's text (the highlighted item's description). */
  get helpText(): string { return this.descWindow.text; }
  /** The result of the last item used; it stays until the next item is chosen (E6). */
  get resultMessage(): string { return this.resultText.text; }
  /** The item list's cursor. */
  get selectedIndex(): number { return this.itemMenu.selectedIndex; }
  /** The item rows, with whether each can be chosen. */
  get itemRows(): Array<{ label: string; enabled: boolean }> {
    return this.listItems().map((i) => ({ label: i.label, enabled: i.enabled !== false }));
  }
  /** The party window's rows (`NAME  HP cur/max  STATUS`); [] while the item card is shown in their place. */
  get partyLabels(): string[] {
    if (this.card.visible) return [];
    return this.targetMenu ? this.targetRows().map((r) => r.label) : this.partyRows.map((t) => t.text);
  }
  /** The target cursor while choosing who gets the item, or -1. */
  get targetIndex(): number { return this.targetMenu?.selectedIndex ?? -1; }
  /** The Yes/No prompt's text, or '' when none is open. */
  get confirmPrompt(): string { return this.rest.prompt; }
  /** The item card's text lines with their top y (gear under the cursor), else []. */
  get cardLines(): Array<{ text: string; y: number }> { return this.card.lines; }
  /** The item id whose picture the card draws (gear), or null. */
  get cardImage(): string | null { return this.card.imageId; }
  /** The item id whose picture is drawn under the party rows (a consumable or key item), and where in the party window. */
  get rowPicture(): string | null { return this.picture.imageId; }
  get rowPictureRect(): PictureRect | null { return this.picture.imageRect; }
  /** `Can equip: <names>` under the card, or ''. */
  get canEquipLine(): string { return this.card.canEquipLine; }
  /** The screen y just under the card's last line (`Can equip`), or 0 while no card is shown. */
  get cardBottom(): number { return this.card.visible ? ITEM_PARTY_RECT.y + this.card.position.y + this.card.bottom : 0; }
  get listRect(): ItemMenuRect { return { ...ITEM_LIST_RECT }; }
  get partyRect(): ItemMenuRect { return { ...ITEM_PARTY_RECT }; }

  private listItems(): MenuItem[] {
    const items: MenuItem[] = this.game.inventory.getAll().map(({ itemId, quantity }) => {
      const data = ItemRegistry.getItem(itemId);
      // consumables are used and gear is equipped (quick equip) from here; key items are never used (E7)
      return { label: `${data?.name ?? itemId} x${quantity}`, value: itemId, enabled: data?.type === 'consumable' || isGear(data) };
    });
    if (items.length === 0) items.push({ label: 'No items', value: '', enabled: false });
    return items;
  }

  /** `keepIndex`: rebuild with the cursor where it was (clamped), e.g. after using an item. */
  private buildItemMenu(keepIndex = false): void {
    const initialIndex = keepIndex && this.itemMenu ? this.itemMenu.selectedIndex : undefined;
    if (this.itemMenu) this.itemWindow.removeChild(this.itemMenu);
    this.itemMenu = new Menu({
      items: this.listItems(),
      x: this.itemWindow.contentX,
      y: this.itemWindow.contentY,
      maxVisible: 10,
      initialIndex,
      eventBus: this.game.events,
      onSelect: (item) => this.onItemSelect(item),
      onCancel: () => this.game.scenes.pop(),
    });
    this.itemWindow.addChild(this.itemMenu);
    this.updateDescription();
  }

  private targetRows(): MenuItem[] {
    return targetRows(this.game.party.all);
  }

  /** The party's HP and status; `asTargets` puts the cursor on it to pick who gets the item. */
  private showParty(asTargets: boolean): void {
    for (const t of this.partyRows) this.partyWindow.removeChild(t);
    this.partyRows = [];
    if (this.targetMenu) this.partyWindow.removeChild(this.targetMenu);
    this.targetMenu = undefined;
    const rows = this.targetRows();
    if (asTargets) {
      this.targetMenu = new Menu({
        items: rows,
        x: this.partyWindow.contentX,
        y: this.partyWindow.contentY,
        initialIndex: initialItemTargetIndex(this.game.party.all, this.selectedItemId), // U8: who needs it
        eventBus: this.game.events,
        onSelect: (item) => this.onTargetSelect(item),
        onCancel: () => this.backToItems(),
      });
      this.partyWindow.addChild(this.targetMenu);
      return;
    }
    rows.forEach((r, i) => {
      const t = new BitmapText({ text: r.label, style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: 0xffffff } });
      // lined up with the menu's labels (they sit one cursor width in)
      t.position.set(this.partyWindow.contentX + MENU_LINE_HEIGHT, this.partyWindow.contentY + i * MENU_LINE_HEIGHT);
      this.partyRows.push(this.partyWindow.addChild(t));
    });
  }

  update(_dt: number): void {
    if (this.phase === 'confirm') {
      this.rest.update(this.game.input);
    } else if (this.phase === 'equip') {
      this.equipPrompt.update(this.game.input);
    } else if (this.phase === 'selectItem') {
      const prevIdx = this.itemMenu.selectedIndex;
      this.itemMenu.update(this.game.input);
      if (this.phase === 'selectItem' && this.itemMenu.selectedIndex !== prevIdx) this.updateDescription();
    } else {
      this.targetMenu?.update(this.game.input);
    }
  }

  onPause(): void {}
  onResume(): void {}
  exit(): void {}

  private updateDescription(): void {
    const item = ItemRegistry.getItem(this.itemMenu.selectedItem.value);
    const gear = isGear(item);
    this.descWindow.setText(gear ? gearHelp(item) : item?.description ?? '');
    // pass ID: on gear the card takes the place of the party rows (and of the last result, which returns with them)
    this.card.show(this.phase === 'selectItem' ? item : undefined, this.game.party.all);
    this.picture.show(gear ? undefined : item);
    for (const t of this.partyRows) t.visible = !this.card.visible;
    // a quick equip's result stays in view under the card, on the window's last line (where the prompt was)
    this.resultText.visible = !this.card.visible || this.equipResult;
    this.resultText.position.y = this.partyWindow.contentY + resultLineY(this.card.visible, this.partyWindow.contentHeight);
  }

  private onItemSelect(item: MenuItem): void {
    this.selectedItemId = item.value;
    this.resultText.text = '';
    this.equipResult = false;
    const data = ItemRegistry.getItem(item.value);
    if (data && isGear(data)) {
      this.phase = 'equip';
      this.itemMenu.setActive(false);
      this.equipPrompt.open(data, this.game, (message) => {
        this.resultText.text = message;
        this.equipResult = message !== '';
        this.backToItems();
      });
      return;
    }
    if (ItemEffects.isPartyItem(item.value)) {
      // MS-8: camping only where the map allows it (FF1: the world map); the item is kept
      const exploration = this.game.scenes.get<ExplorationScene>('exploration');
      if (!(exploration?.canCamp() ?? false)) {
        this.resultText.text = "You can't camp here.";
        return;
      }
      this.phase = 'confirm';
      this.itemMenu.setActive(false);
      // Tent and Cabin ask first (E6); Yes rests the party, No keeps the item
      this.rest.ask(item.value, this.game, (message) => {
        this.resultText.text = message;
        this.backToItems();
      });
      return;
    }
    this.phase = 'selectTarget';
    this.itemMenu.setActive(false);
    this.showParty(true);
  }

  private onTargetSelect(item: MenuItem): void {
    const target = this.game.party.get(Number(item.value));
    if (target) this.resultText.text = ItemEffects.applyItemEffect(this.selectedItemId, target, this.game.inventory).message;
    this.backToItems();
  }

  /** Back to the list, keeping its place, with the party's new HP shown. */
  private backToItems(): void {
    this.phase = 'selectItem';
    this.showParty(false);
    this.buildItemMenu(true);
  }
}
