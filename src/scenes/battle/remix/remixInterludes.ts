/**
 * Step B6 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 14): a form chain's interludes in the Remix battle. The machine changes
 * the form with the action that reached it; this holds battle time once that action has played and runs the classic
 * `FormChangeView` (the script, the swap, the colossus view), and plays the script a phase line names (the crack).
 */
import type { BattleMessage } from '../../../battle/ActionResolution.js';
import type { StagedAction } from '../../../battle/remix/remixTurn.js';
import { FormChangeView, type FormChangeDeps } from '../formChangeView.js';

export class RemixInterludes {
  private readonly view: FormChangeView;
  private waiting = false;
  private running = false;

  constructor(private readonly deps: FormChangeDeps) { this.view = new FormChangeView(deps); }

  /** A form change is waiting for its action to end. */
  get pending(): boolean { return this.waiting; }
  /** A script is playing: the battle waits. */
  get playing(): boolean { return this.running; }

  /** The action that took the stage: its form change is kept for the action's end. */
  note(action: StagedAction): void {
    if (!action.formChange) return;
    this.view.queue({ done: false, messages: [], damageEvents: [], missed: false, formChange: action.formChange });
    this.waiting = true;
  }

  /** A phase line that names a script plays it in place of the line; false: show the text. */
  line(line: BattleMessage): boolean {
    this.running = this.view.startLine(line);
    return this.running;
  }

  /** One frame; `due`: the waiting change may start now. True while the battle waits. */
  update(dt: number, confirm: boolean, due: boolean): boolean {
    if (!this.running && this.waiting && due) { this.waiting = false; this.running = this.view.start(); }
    if (!this.running) return false;
    if (this.view.update(dt, confirm)) { this.running = false; this.deps.setMessage(''); }
    return true;
  }
}
