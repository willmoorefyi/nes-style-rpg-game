/**
 * The wait for a chest guard's fight to end (pass CG-2; split from FieldNpcActions.ts by pass TD,
 * docs/TECH_DEBT_PLAN.md W6): one `battleEnd` listener that removes itself when it runs, and that `cancel` removes
 * when the field is reset before the fight ended (it used to stay and answer the next battle's end).
 */
import type { EventBus } from '../../core/EventBus.js';

export class GuardWatch {
  private onEnd: (() => void) | null = null;

  constructor(private readonly events: EventBus) {}

  /** Run `then` once, at the next `battleEnd` (after the handlers registered before this call). */
  arm(then: () => void): void {
    this.cancel();
    const onEnd = (): void => { this.cancel(); then(); };
    this.onEnd = onEnd;
    this.events.on('battleEnd', onEnd);
  }

  /** Stop waiting (no effect when nothing is armed). */
  cancel(): void {
    if (this.onEnd) this.events.off('battleEnd', this.onEnd);
    this.onEnd = null;
  }
}
