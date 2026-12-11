/**
 * No bounce (PT3-R1, docs/PLAYTEST_PT3_PLAN.md R1 / Rev 2.1): a shut gate refuses the step in place. The hero's
 * PlayerController asks `refuse(to)` before a step starts (its `moveGuard`); a shut gate (fieldRules.gateRefusal)
 * keeps the hero on its cell, turned to face the gate, and its message shows once per press: holding the direction
 * says nothing more, and only a frame with no direction held (`frame`) lets the next press say it again. Every gate is
 * refused so: the locked doors (mystic_key), the bridge, the time gate. A gate whose message resolves empty (a
 * conditional message with only its open line) refuses silently (CS-7: a gate on a lever's own cell, so a press there
 * reaches the lever, CS-L138).
 *
 * Playtest fix 4 (CS-L172): a step into a blocked cell (`blocked`) that a map refusal covers (`MapData.refusals`, the
 * rot mist) says its lines the same way, once per press.
 */
import type { InputManager } from '../../core/InputManager.js';
import type { MapData } from '../../types/index.js';
import { gateCheck, gateRefusal, type FieldState } from '../../systems/fieldRules.js';
import { refusalAt } from '../../systems/fieldRefusals.js';

export interface GateRefusalDeps {
  map: () => MapData | null;
  /** The hero's cell and the field state of its mode now (FieldVehicles.fieldState). */
  hero: () => { x: number; y: number; state: FieldState } | null;
  say: (message: string | string[]) => void;
  input: Pick<InputManager, 'isPressed'>;
}

const DIRECTIONS = ['up', 'down', 'left', 'right'] as const;

export class FieldGateRefusal {
  /** The gate cell refused during the current press ("x,y"), or null. */
  private refused: string | null = null;

  constructor(private readonly deps: GateRefusalDeps) {}

  /** Each free field frame: with no direction held the press has ended. */
  frame(): void {
    if (!DIRECTIONS.some((d) => this.deps.input.isPressed(d))) this.refused = null;
  }

  /** True when a shut gate refuses the step to `to` (the move must not start); says its message once per press. */
  refuse(to: { x: number; y: number }): boolean {
    const map = this.deps.map();
    const hero = this.deps.hero();
    if (!map || !hero) return false;
    const gate = gateRefusal(map, hero, to, hero.state.mode, hero.state);
    if (!gate) return false;
    const key = `${to.x},${to.y}`;
    if (this.refused !== key) {
      this.refused = key;
      const message = gateCheck(gate, hero.state).message;
      if (message) this.deps.say(message);               // CS-7: an empty message refuses silently (a look's own cell)
    }
    return true;
  }

  /** CS-L172: the hero bumped the blocked cell `to`; a map refusal there says its lines once per press. */
  blocked(to: { x: number; y: number }): boolean {
    const map = this.deps.map();
    const hero = this.deps.hero();
    if (!map || !hero) return true;
    const lines = refusalAt(map, to, hero.state.flags);
    const key = `${to.x},${to.y}`;
    if (lines && this.refused !== key) {
      this.refused = key;
      this.deps.say(lines);
    }
    return true;
  }
}
