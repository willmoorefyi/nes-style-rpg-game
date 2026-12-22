/**
 * Step B4 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 4): a hero of the rear stands further from the enemies. The sprite snaps
 * to its row at the battle's start and when a Row command takes the stage (the step between the rows is not animated).
 */
import type { Container } from 'pixi.js';
import { partyId } from '../../../battle/battleIds.js';
import type { BattleRows } from '../../../battle/remix/remixRows.js';

/** How far right of its slot a rear hero stands. */
export const REAR_DX = 96;

export class RemixRowView {
  private readonly applied: number[] = [];

  constructor(private readonly rows: BattleRows, private readonly sprites: () => readonly Container[]) {}

  /** Moves every hero's sprite to the row it fights from. */
  sync(): void {
    this.sprites().forEach((sprite, i) => {
      const want = this.rows.hero(partyId(i)) === 'rear' ? REAR_DX : 0;
      sprite.x += want - (this.applied[i] ?? 0);
      this.applied[i] = want;
    });
  }

  /** A sprite was replaced (its art arrived): the new one takes the old one's row. */
  swapped(next: Container): void {
    const i = this.sprites().indexOf(next);
    if (i >= 0) next.x += this.applied[i] ?? 0;
  }
}
