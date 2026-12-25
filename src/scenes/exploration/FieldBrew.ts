/**
 * The brewer's offer in the field (the user's ruling of 2026-12-24; Remix only, `RemixWorld.brew` is null in Classic):
 * after her own lines Matoya offers a bottle. The Yes / No shows the price, the bottles left and the battles until the
 * next batch; without the items, the gold, the bag room or a bottle she says why instead. The rules are
 * src/systems/brew.ts, the numbers assets/data/remix/brew.yaml.
 */
import type { Game } from '../../core/Game.js';
import type { MapData } from '../../types/index.js';
import type { RemixBrew } from '../../types/remix.js';
import type { DialogManager } from '../../systems/DialogManager.js';
import { RemixWorld } from '../../data/remix/RemixWorld.js';
import { ItemRegistry } from '../../data/ItemRegistry.js';
import { brewBottle, brewRefusal, brewState, type BrewPurse, type BrewRefusal } from '../../systems/brew.js';
import { cantCarryText, countedName, itemPhrase, pickupName, receivedText } from '../../systems/pickupText.js';
import { PurchaseScene } from '../PurchaseScene.js';

/** The scene name the brew's question is pushed under (re-registered on every offer). */
export const BREW_SCENE = '_brew';

export interface BrewHost {
  game: Game;
  dialog: Pick<DialogManager, 'start'>;
  map: () => MapData | null;
}

/** The brew `npcId` offers on this map now, or null (Classic, another NPC, or her flag not yet set). */
export function brewAt(host: BrewHost, npcId: string): RemixBrew | null {
  const rule = RemixWorld.brew;
  if (!rule || rule.npc !== npcId || host.map()?.id !== rule.map) return null;
  return !rule.requires || host.game.gameFlags.has(rule.requires) ? rule : null;
}

const counted = (itemId: string, n: number): string => countedName(ItemRegistry.getItem(itemId) ?? { name: pickupName(itemId) }, n);
const battles = (n: number): string => `${n} more battle${n === 1 ? '' : 's'}`;
/** "2 Potions and 1000 G" */
export const brewPrice = (rule: RemixBrew): string => `${counted(rule.takes.item, rule.takes.count)} and ${rule.takes.gold} G`;

/** The question: the price, the bottles left, the battles until the next batch, the party's own stock. */
export function brewPrompt(rule: RemixBrew, p: BrewPurse): string {
  const { left, wait } = brewState(rule, p.flags);
  const next = wait > 0 ? `  Next batch: ${battles(wait)}` : '';
  return `Brew ${itemPhrase(rule.gives)} for ${brewPrice(rule)}?\nBottles left: ${left} of ${rule.batch}${next}\n`
    + `You have: ${counted(rule.takes.item, p.inventory.getQuantity(rule.takes.item))}`;
}

/** Why there is no bottle, in the keeper's words. */
export function brewRefusalText(rule: RemixBrew, p: BrewPurse, why: BrewRefusal): string {
  const { left, wait } = brewState(rule, p.flags);
  if (why === 'soldOut') return `${rule.keeper}: The pot is empty. Win ${battles(wait)} and the next batch of ${rule.batch} will be ready.`;
  if (why === 'bag') return cantCarryText(rule.gives);
  const stock = `${left} of ${rule.batch} bottles left${wait > 0 ? `, the next batch after ${battles(wait)}` : ''}`;
  const lack = why === 'gold' ? `${p.party.gold} G` : counted(rule.takes.item, p.inventory.getQuantity(rule.takes.item));
  return `${rule.keeper}: A bottle takes ${brewPrice(rule)} (${stock}). You have only ${lack}.`;
}

/**
 * Make the offer of `npcId` (after its dialog closed). False when it brews nothing here. Yes brews one bottle, says
 * so and calls `again` (the offer returns when those lines close); No, or a refusal, ends it.
 */
export function offerBrew(host: BrewHost, npcId: string, again: () => void): boolean {
  const rule = brewAt(host, npcId);
  if (!rule) return false;
  const { game, dialog } = host;
  const purse = (): BrewPurse => ({ flags: game.gameFlags, inventory: game.inventory, party: game.party });
  const refusal = brewRefusal(rule, purse());
  if (refusal) {
    dialog.start([brewRefusalText(rule, purse(), refusal)]);
    return true;
  }
  const answer = (yes: boolean): void => {
    if (!yes) {
      dialog.start(['Another time, then.']);
      return;
    }
    const failed = brewBottle(rule, purse());   // on the state as it is now
    if (failed) {
      dialog.start([brewRefusalText(rule, purse(), failed)]);
      return;
    }
    dialog.start([`You handed over ${brewPrice(rule)}.`, receivedText(rule.gives)]);
    again();
  };
  game.scenes.register(BREW_SCENE, new PurchaseScene(game, brewPrompt(rule, purse()), answer));
  game.scenes.push(BREW_SCENE).catch((e) => console.error('The brew failed to open:', e));
  return true;
}
