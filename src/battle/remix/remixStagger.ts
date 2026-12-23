/**
 * Stagger's bookkeeping (docs/REMIX_BATTLE_SYSTEM_PLAN.md 5; abilities step A1b, docs/REMIX_ABILITIES_PLAN.md 3.3,
 * 12.6): a key strike puts off its target's next action by a number of battle seconds, however busy the stage is.
 * An enemy waiting for the stage leaves the queue for that time and comes back at its end; one still filling loses
 * what its gauge fills in that time. Once between two of the target's own turns; never a form's arrival turn.
 */
import type { RemixStaggerRules } from '../../types/remix.js';
import type { EnemyInstance } from '../types.js';
import type { AtbClock } from './AtbClock.js';

const EPSILON = 1e-9;

export class Staggers {
  /** Enemies that cannot be staggered before their own next turn. */
  private readonly marked = new Set<string>();
  /** Enemies out of the queue, by the battle second each may join it again. */
  private readonly hold = new Map<string, number>();

  constructor(private readonly rules: RemixStaggerRules | undefined, private readonly clock: AtbClock) {}

  /** May `enemy` be staggered now? (`acting`: it is on stage.) */
  open(enemy: EnemyInstance | undefined, acting: boolean): enemy is EnemyInstance {
    return !!this.rules && !!enemy && enemy.currentHp > 0 && !acting && !this.marked.has(enemy.id) && !this.clock.isHeld(enemy.id);
  }

  /** Stagger `enemy`; `queued`: it was waiting for the stage (the caller has taken it out of the queue). */
  apply(enemy: EnemyInstance, queued: boolean): void {
    const seconds = (enemy.data.atb?.boss ? this.rules?.bossSeconds : this.rules?.seconds) ?? 0;
    if (queued) this.hold.set(enemy.id, this.clock.time + seconds);
    else this.clock.take(enemy.id, (100 * seconds) / this.clock.fillSeconds(enemy.id));
    this.marked.add(enemy.id);
  }

  /** The enemy's own turn starts: it may be staggered again. */
  turnStarts(id: string): void { this.marked.delete(id); }
  /** This enemy's next turn cannot be staggered (a form's arrival). */
  protect(id: string): void { this.marked.add(id); }
  /** Forget `id` (it fell, or changed form); true when it was held out of the queue. */
  drop(id: string): boolean { this.marked.delete(id); return this.hold.delete(id); }
  heldUntil(id: string): number | null { return this.hold.get(id) ?? null; }
  /** Seconds to the next hold's end (Infinity: none). */
  untilNext(): number { return Math.min(Infinity, ...[...this.hold.values()].map((t) => t - this.clock.time)); }
  /** The enemies whose hold is over now, each taken off the book. */
  due(): string[] {
    const out = [...this.hold].filter(([, until]) => until <= this.clock.time + EPSILON).map(([id]) => id);
    for (const id of out) this.hold.delete(id);
    return out;
  }
  clear(): void { this.marked.clear(); this.hold.clear(); }
}
