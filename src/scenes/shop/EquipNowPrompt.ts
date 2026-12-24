import { BitmapText } from 'pixi.js';
import type { EquipmentSlot, ItemData } from '../../types/index.js';
import type { Character } from '../../entities/Character.js';
import type { Inventory } from '../../entities/Inventory.js';
import type { InputManager } from '../../core/InputManager.js';
import type { EventBus } from '../../core/EventBus.js';
import { Window } from '../../ui/Window.js';
import { Menu, type MenuItem } from '../../ui/Menu.js';
import { nesStyle } from '../../ui/NESFont.js';
import { equipFromBag, slotOf } from '../../entities/EquipmentRules.js';
import { compareEquip } from '../shopComparison.js';
import { HAND_BACK, WHICH_HAND_TITLE, bestHandIndex, comparisonText, handRows, handsFor, signedDiff } from './equipHands.js';
import { LINE_HEIGHT, MENU_LINE_HEIGHT, WINDOW_PADDING } from '../../core/LayoutConstants.js';
import { DETAIL_RECT } from './shopLayout.js';

export const EQUIP_NOW_TITLE = 'Equip it now?';
export const NOT_NOW = 'Not now';
/**
 * Over the comparison panel (whose numbers the rows repeat), clear of the item list, so its price and Have columns
 * stay visible (play test: at x 320 the prompt hid the prices).
 */
const PROMPT_X = DETAIL_RECT.x;
const PROMPT_Y = DETAIL_RECT.y;
const PROMPT_WIDTH = DETAIL_RECT.width;

export interface EquipNowConfig {
  item: ItemData;
  /** How many copies were just bought: the prompt asks again while one is left for another member. */
  copies: number;
  party: readonly Character[];
  inventory: Inventory;
  eventBus?: EventBus;
  /** Called after each member equips a copy, while the prompt may still repeat (the shop redraws its comparison). */
  onEquipped?: (member: Character) => void;
  /** Called once when the prompt closes, with the refusal to show (a full bag for the worn item), if any. */
  onDone: (message?: string) => void;
  /** Elsewhere than the shop (the Item menu's quick equip): where it sits, its title and its last row. */
  place?: { x: number; y: number; width: number };
  title?: string;
  lastRow?: string;
}

/** The prompt's height for a party of `members` (the title, a row each and the last row). */
export function equipPromptHeight(members: number): number {
  return 2 * WINDOW_PADDING + LINE_HEIGHT + 16 + (members + 1) * MENU_LINE_HEIGHT;
}

export { signedDiff };

/**
 * A member can take the item now: the class and slot fit, and they don't already wear one (a two-weapon class with
 * one in the main hand can still take a second in the off hand: `handsFor`).
 */
export function canTakeNow(c: Character, item: ItemData): boolean {
  return handsFor(c, item).length > 0;
}

/** Whether buying `item` should offer "Equip it now?": it is gear and someone can take it. */
export function offersEquipNow(item: ItemData, party: readonly Character[]): boolean {
  return party.some((c) => canTakeNow(c, item));
}

/**
 * Where the cursor starts: the member who can take the item with the largest gain (ATK for weapons, DEF for armour;
 * the first such member on a tie), or "Not now" (the last row) when nobody gains, so mashing confirm never
 * downgrades anyone.
 */
export function bestTakerIndex(item: ItemData, party: readonly Character[]): number {
  let best = party.length;
  let bestDiff = 0;
  party.forEach((c, i) => {
    const hands = handsFor(c, item);
    if (hands.length === 0) return;
    const diff = compareEquip(c, item, hands[0]).diff;
    if (diff > bestDiff) { best = i; bestDiff = diff; }
  });
  return best;
}

/**
 * "Equip it now?" after buying gear (U11): one row per member with the change (`FGHTR  ATK 5→9  +4`, a downgrade
 * reads `FGHTR  ATK 19→15  -4`), the members who can't take it greyed, and "Not now" last. The cursor starts on
 * the biggest gain, or on "Not now" when nobody gains. A pick equips the copy from the bag (`equipFromBag`, the worn
 * item goes back to the bag); the prompt repeats while bought copies remain and another member can take one.
 *
 * Remix: a two-weapon class with its main hand filled is asked "Which hand?" (`equipHands.ts`): a row per hand with
 * its own comparison, and "Back" (as cancel) to the members.
 */
export class EquipNowPrompt extends Window {
  private menu!: Menu;
  private rows: MenuItem[] = [];
  private readonly title: BitmapText;
  private copies: number;
  private done = false;

  constructor(private readonly prompt: EquipNowConfig) {
    super({
      x: prompt.place?.x ?? PROMPT_X, y: prompt.place?.y ?? PROMPT_Y, width: prompt.place?.width ?? PROMPT_WIDTH,
      height: equipPromptHeight(prompt.party.length),
    });
    this.copies = prompt.copies;
    this.title = new BitmapText({ text: '', style: nesStyle() });
    this.title.position.set(this.contentX, this.contentY);
    this.addChild(this.title);
    this.build();
  }

  /** The rows as shown, with whether each can be picked. */
  get labels(): Array<{ label: string; enabled: boolean }> {
    return this.rows.map((r) => ({ label: r.label, enabled: r.enabled !== false }));
  }

  get selectedIndex(): number { return this.menu.selectedIndex; }

  /** The prompt's rectangle on screen (layout tests). */
  get rect(): { x: number; y: number; width: number; height: number } {
    const { x, y } = this.position;
    return { x, y, width: this.contentWidth + 2 * WINDOW_PADDING, height: this.contentHeight + 2 * WINDOW_PADDING };
  }

  update(input: InputManager): void {
    if (!this.done) this.menu.update(input);
  }

  /** The member rows. */
  private build(): void {
    const { item, party } = this.prompt;
    const slot = slotOf(item);
    const nameWidth = Math.max(0, ...party.map((c) => c.name.length));
    this.rows = party.map((c, i) => {
      const name = c.name.padEnd(nameWidth);
      if (!slot || !c.canEquipIn(slot, item)) return { label: `${name}  can't equip`, value: String(i), enabled: false };
      const hands = handsFor(c, item);
      if (hands.length === 0) return { label: `${name}  equipped`, value: String(i), enabled: false };
      return { label: `${name}  ${comparisonText(compareEquip(c, item, hands[0]))}`, value: String(i) };
    });
    this.rows.push({ label: this.prompt.lastRow ?? NOT_NOW, value: '' });
    this.showMenu(this.prompt.title ?? EQUIP_NOW_TITLE, bestTakerIndex(item, party), (v) => this.pickMember(v), () => this.finish());
  }

  /** "Which hand?" for a member with more than one (Remix: a two-weapon class with its main hand filled). */
  private buildHands(member: Character, hands: readonly EquipmentSlot[]): void {
    const { item } = this.prompt;
    this.rows = handRows(member, item, hands).map((label, i) => ({ label, value: String(i) }));
    this.rows.push({ label: HAND_BACK, value: '' });
    const pick = (v: string): void => { if (v === '') this.build(); else this.equip(member, hands[Number(v)]); };
    this.showMenu(WHICH_HAND_TITLE, bestHandIndex(member, item, hands), pick, () => this.build());
  }

  private showMenu(title: string, initialIndex: number, onPick: (value: string) => void, onCancel: () => void): void {
    if (this.menu) this.removeChild(this.menu);
    this.title.text = title;
    this.menu = new Menu({
      items: this.rows,
      x: this.contentX,
      y: this.contentY + LINE_HEIGHT + 16,
      initialIndex,
      eventBus: this.prompt.eventBus,
      onSelect: (row) => onPick(row.value),
      onCancel,
    });
    this.addChild(this.menu);
  }

  private pickMember(value: string): void {
    const member = value === '' ? undefined : this.prompt.party[Number(value)];
    const hands = member ? handsFor(member, this.prompt.item) : [];
    if (!member || hands.length === 0) { this.finish(); return; }
    if (hands.length > 1) this.buildHands(member, hands);
    else this.equip(member, hands[0]);
  }

  private equip(member: Character, slot: EquipmentSlot): void {
    const { item, party, inventory } = this.prompt;
    const result = equipFromBag(member, slot, item, inventory);
    if (!result.ok) { this.finish(result.message); return; }
    this.copies--;
    this.prompt.onEquipped?.(member);
    if (this.copies > 0 && inventory.has(item.id) && offersEquipNow(item, party)) this.build();
    else this.finish();
  }

  private finish(message?: string): void {
    if (this.done) return;
    this.done = true;
    this.prompt.onDone(message);
  }
}
