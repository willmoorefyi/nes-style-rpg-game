/**
 * Who waits where in a Remix battle (docs/REMIX_ATB_CORE_PLAN.md 1.2): the heroes ready for a command, the actions
 * queued for the stage, the combatants whose full gauge is spoken for, and the item units a waiting command holds.
 * `settle` brings them in line with the field; a raging hero's turn is queued here (abilities step A4b).
 */
import type { Character } from '../../entities/Character.js';
import type { BattleCommand } from '../BattleCommands.js';
import { losesTurn, type TickSubject } from '../StatusTick.js';
import type { EnemyInstance } from '../types.js';
import { rageCommand } from './abilities/rage.js';
import type { AtbClock } from './AtbClock.js';
import type { AbilityState } from './remixAbilityState.js';
import type { BattleMarks } from './remixMarks.js';
import { endFirstStrike } from './remixOpening.js';
import type { RemixBattleConfig } from './remixRows.js';
import type { Staggers } from './remixStagger.js';
import type { QueueEntry } from './remixTurn.js';

export interface ListsHost {
  clock: AtbClock;
  partyById: ReadonlyMap<string, Character>;
  enemies: readonly EnemyInstance[];
  marks: BattleMarks;
  abilities: AbilityState;
  staggers: Staggers;
  inventory: RemixBattleConfig['inventory'];
  rng: () => number;
  /** The combatants a first strike's window is still open for (the lists take the fallen out). */
  firstStrike: Set<string>;
  /** The actor on stage, if one is. */
  acting(): string | undefined;
  subject(id: string, isEnemy: boolean): TickSubject | null;
}

export class TurnLists {
  /** The heroes waiting for a command, in fill order (battle ids). */
  readonly ready: string[] = [];
  /** The actions waiting for the stage, the next first. */
  readonly queue: QueueEntry[] = [];
  /** Combatants whose full gauge is already spoken for (ready, queued or on stage). */
  readonly waiting = new Set<string>();
  private readonly held = new Map<string, number>();

  constructor(private readonly host: ListsHost) {}

  /** Units of `itemId` no waiting command holds. */
  freeItems(itemId: string): number {
    return (this.host.inventory?.getQuantity(itemId) ?? 0) - (this.held.get(itemId) ?? 0);
  }

  /** A ready hero's command joins the queue's end, holding its item's unit; false when no unit is free. */
  enqueue(at: number, command: BattleCommand): boolean {
    if (command.type === 'item' && command.itemId) {
      if (this.freeItems(command.itemId) <= 0) return false;
      this.held.set(command.itemId, (this.held.get(command.itemId) ?? 0) + 1);
    }
    this.ready.splice(at, 1);
    this.queue.push({ id: command.actorId, isEnemy: false, command });
    return true;
  }

  /** The entry leaves the queue: the unit its item command held is free again. */
  release(entry: QueueEntry): void {
    const id = entry.command?.type === 'item' ? entry.command.itemId : undefined;
    if (id) this.held.set(id, Math.max(0, (this.held.get(id) ?? 0) - 1));
  }

  /** The hero goes to the end of the ready list (the gauge stays full). */
  defer(heroId: string): void {
    const at = this.ready.indexOf(heroId);
    if (at >= 0) this.ready.push(...this.ready.splice(at, 1));
  }

  /** Take `id`'s waiting action out of the queue; returns whether it had one. */
  pull(id: string): boolean {
    const at = this.queue.findIndex((q) => q.id === id);
    if (at >= 0) this.queue.splice(at, 1);
    return at >= 0;
  }

  /** Bring the lists in line with the field: the fallen and the stone leave them, the helpless lose their menu, full gauges join. */
  settle(): void {
    const { clock, partyById, enemies, marks, abilities, staggers, firstStrike } = this.host;
    const acting = this.host.acting();
    const out = (id: string): boolean => clock.fillSeconds(id) === Infinity;
    const helplessHero = (id: string): boolean => losesTurn(this.host.subject(id, false)!);
    for (const id of [...partyById.keys(), ...enemies.map((e) => e.id)]) {
      if (!out(id) || id === acting) continue;
      const hero = partyById.get(id);
      if (!hero || hero.currentHp <= 0) { clock.reset(id); clock.clearSpeed(id); marks.fell(id); abilities.drop(id); }
      this.waiting.delete(id);
      staggers.drop(id);
      firstStrike.delete(id);
    }
    for (const id of staggers.due()) this.queue.push({ id, isEnemy: true });   // a stagger's delay is over: the queue's end
    for (let i = this.ready.length - 1; i >= 0; i--) {
      const id = this.ready[i];
      const helpless = !out(id) && helplessHero(id);
      if (out(id) || helpless) this.ready.splice(i, 1);
      if (helpless) this.queue.push({ id, isEnemy: false });
    }
    for (let i = this.queue.length - 1; i >= 0; i--) if (out(this.queue[i].id)) this.release(this.queue.splice(i, 1)[0]);
    for (const id of [...partyById.keys(), ...enemies.map((e) => e.id)]) {
      if (out(id) || !clock.isFull(id) || this.waiting.has(id)) continue;
      this.waiting.add(id);
      const hero = partyById.get(id);
      // abilities step A4b: a raging hero has no menu; its Fight is queued as a lost turn is
      const raged = hero && marks.isRaging(id) && !helplessHero(id) ? rageCommand(id, enemies, this.host.rng) : null;
      if (raged) this.queue.push({ id, isEnemy: false, command: raged });
      else if (hero && !helplessHero(id)) this.ready.push(id);
      else this.queue.push({ id, isEnemy: !hero });
    }
    if (firstStrike.size === 0) endFirstStrike(clock, enemies.map((e) => e.id));
  }

  /** The battle is over: nobody waits, nothing is held. */
  clear(): void {
    this.queue.length = 0;
    this.ready.length = 0;
    this.held.clear();
  }
}
