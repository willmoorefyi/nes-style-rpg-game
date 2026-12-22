/**
 * Item cooldowns in a Remix battle (docs/REMIX_ABILITIES_PLAN.md 5, 12.14, 15): party-wide by item id, in battle
 * seconds. A consumable's starts when its use succeeds; a worn item that casts a spell has one too (`worn`). An item
 * the rules do not list has none.
 */
import type { BattleCommand } from '../BattleCommands.js';
import type { RemixBattleRules } from '../../types/remix.js';

export const NOT_READY = 'Not ready.';

export class ItemCooldowns {
  private readonly until = new Map<string, number>();
  constructor(private readonly rules: RemixBattleRules['items'], private readonly now: () => number) {}

  /** The item a command spends a cooldown on: a consumable's id, or the worn item a cast comes from. */
  static itemOf(cmd: BattleCommand): { id: string; worn: boolean } | null {
    if (cmd.type === 'item' && cmd.itemId) return { id: cmd.itemId, worn: false };
    if (cmd.type === 'magic' && cmd.viaItem) return { id: cmd.viaItem, worn: true };
    return null;
  }

  /** Battle seconds until `itemId` may be used again (0: ready). */
  readyIn(itemId: string): number { return Math.max(0, (this.until.get(itemId) ?? 0) - this.now()); }
  /** Whether a command's item is cooling. */
  blocks(cmd: BattleCommand): boolean {
    const item = ItemCooldowns.itemOf(cmd);
    return !!item && this.readyIn(item.id) > 0;
  }
  /** The command's item was used with success: its cooldown starts. */
  used(cmd: BattleCommand): void {
    const item = ItemCooldowns.itemOf(cmd);
    const seconds = !item ? 0 : item.worn ? this.rules?.worn ?? 0 : this.rules?.cooldown[item.id] ?? 0;
    if (item && seconds > 0) this.until.set(item.id, this.now() + seconds);
  }
  clear(): void { this.until.clear(); }
}
