/** The Item menu's Tent / Cabin question (E6), moved out of `ItemMenuScene` to keep it under its line ceiling. */
import type { Container } from 'pixi.js';
import type { ItemData } from '../../types/index.js';
import type { Game } from '../../core/Game.js';
import type { InputManager } from '../../core/InputManager.js';
import { ConfirmBox } from '../../ui/ConfirmBox.js';
import { ItemRegistry } from '../../data/ItemRegistry.js';
import { ItemEffects } from '../../systems/ItemEffects.js';

/** The confirm question for a party item: its data `prompt` (what resting does, E6), else "Use <name>?". */
export function restPrompt(item: Pick<ItemData, 'name' | 'prompt'> | undefined, itemId: string): string {
  return item?.prompt ?? `Use ${item?.name ?? itemId}?`;
}

export class ItemMenuRest {
  private box?: ConfirmBox;

  /** `host`: the container the Yes/No box is drawn in. */
  constructor(private readonly host: Container) {}

  /** The Yes/No prompt's text, or '' when none is open. */
  get prompt(): string { return this.box?.prompt ?? ''; }

  /** Tent and Cabin ask first; Yes rests the party (and offers a save), No keeps the item. `onDone`: the result, '' on No. */
  ask(itemId: string, game: Game, onDone: (message: string) => void): void {
    this.close();
    this.box = new ConfirmBox({
      prompt: restPrompt(ItemRegistry.getItem(itemId), itemId),
      eventBus: game.events,
      onAnswer: (yes) => {
        this.close();
        let message = '';
        if (yes) {
          const result = ItemEffects.applyPartyItemEffect(itemId, game.party.all, game.inventory);
          message = result.message;
          if (result.success && ItemEffects.offersSave(itemId)) game.scenes.push('saveMenu');
        }
        onDone(message);
      },
    });
    this.host.addChild(this.box);
  }

  update(input: InputManager): void { this.box?.update(input); }

  close(): void {
    if (this.box) this.host.removeChild(this.box);
    this.box = undefined;
  }
}
