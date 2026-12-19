/**
 * Quick equip (the owner's request, 2026-12-19): confirm on a weapon or armour row of the Item menu asks
 * "Equip on whom?" under the item card. It is the shop's `EquipNowPrompt` (the same rows, cursor rule and
 * `equipFromBag` path: the item leaves the bag, the worn one returns to it), bottom-aligned in the party window,
 * for one copy, with "Cancel" as its last row.
 */
import type { Container } from 'pixi.js';
import type { ItemData } from '../../types/index.js';
import type { Game } from '../../core/Game.js';
import type { InputManager } from '../../core/InputManager.js';
import { LINE_HEIGHT, MENU_LINE_HEIGHT, WINDOW_PADDING } from '../../core/LayoutConstants.js';
import { EquipNowPrompt, equipPromptHeight } from '../shop/EquipNowPrompt.js';
import type { ItemMenuRect } from './itemMenuLayout.js';

export const EQUIP_WHOM_TITLE = 'Equip on whom?';
export const EQUIP_CANCEL = 'Cancel';
export const EQUIP_HELP = 'Confirm to equip.';

/** The help bar on a gear row: the description, then how to equip it. */
export function gearHelp(item: ItemData | undefined): string {
  return `${item?.description ?? ''} ${EQUIP_HELP}`.trimStart();
}

/** The result line after a quick equip. */
export function equippedText(memberName: string, item: ItemData): string {
  return `${memberName} equipped ${item.name}.`;
}

/**
 * The result line's y in the party window's content `contentHeight` px tall: row 6 under the party rows, or the
 * last line of the window (where the prompt was) while a card is shown.
 */
export function resultLineY(underCard: boolean, contentHeight: number): number {
  return underCard ? contentHeight - LINE_HEIGHT : 5 * MENU_LINE_HEIGHT;
}

export class ItemMenuEquip {
  private prompt?: EquipNowPrompt;

  /** `host`: the container the prompt is drawn in (screen coordinates); `area`: the party window it sits inside. */
  constructor(private readonly host: Container, private readonly area: ItemMenuRect) {}

  /** The prompt's rows while it is open, else []. */
  get rows(): Array<{ label: string; enabled: boolean }> { return this.prompt?.labels ?? []; }
  /** The prompt's rectangle on screen while it is open, else null. */
  get rect(): ItemMenuRect | null { return this.prompt?.rect ?? null; }
  get selectedIndex(): number { return this.prompt?.selectedIndex ?? -1; }

  /**
   * Open the prompt for `item`. `onDone` gets the line to show when it closes: who equipped it, the refusal
   * (a full bag for the worn item), or '' when the player backed out.
   */
  open(item: ItemData, game: Game, onDone: (message: string) => void): void {
    this.close();
    const party = game.party.all;
    const height = equipPromptHeight(party.length);
    let equipped = '';
    this.prompt = new EquipNowPrompt({
      item, copies: 1, party, inventory: game.inventory, eventBus: game.events,
      title: EQUIP_WHOM_TITLE,
      lastRow: EQUIP_CANCEL,
      place: {
        x: this.area.x + WINDOW_PADDING,
        y: this.area.y + this.area.height - WINDOW_PADDING - height,
        width: this.area.width - 2 * WINDOW_PADDING,
      },
      onEquipped: (member) => { equipped = equippedText(member.name, item); },
      onDone: (message) => {
        this.close();
        onDone(message ?? equipped);
      },
    });
    this.host.addChild(this.prompt);
  }

  update(input: InputManager): void { this.prompt?.update(input); }

  close(): void {
    if (this.prompt) this.host.removeChild(this.prompt);
    this.prompt = undefined;
  }
}
