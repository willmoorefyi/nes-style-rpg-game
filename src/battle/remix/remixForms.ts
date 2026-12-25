/**
 * Step B6 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 8; docs/REMIX_MODE_PLAN.md 4.7): a boss's form chain under ATB. The classic
 * rules (src/battle/bossForms.ts: one HP pool, the floors, a form changed right after the action that reached it, the
 * arrival turn) on the Remix machine's lists: no queued enemy command exists to choose again (an enemy chooses when it
 * takes the stage), and the arrival turn is the new form at the head of the action queue.
 */
import type { Character } from '../../entities/Character.js';
import type { EnemyData, SpellData } from '../../types/index.js';
import type { AtbRules } from '../../types/remix.js';
import { resolvePendingForms, type FormChangeResult } from '../bossForms.js';
import type { EnemyInstance, QueuedAction } from '../types.js';
import type { AtbClock, ClockUnit } from './AtbClock.js';
import { enemyPace } from './atbRules.js';
import type { AbilityState } from './remixAbilityState.js';
import type { TurnLists } from './remixLists.js';
import type { Staggers } from './remixStagger.js';
import type { StagedAction } from './remixTurn.js';

export interface RemixFormChange { change: FormChangeResult; enemy: EnemyInstance; arrival: boolean }

/** Change the form of an enemy that reached its form phase (one a call); `say` gets a phase line that has no interlude. */
export function changeForm(forms: ReadonlyMap<string, EnemyData>, spells: readonly SpellData[], party: readonly Character[],
  enemies: readonly EnemyInstance[], turn: number, rng: () => number, say: (text: string) => void): RemixFormChange | null {
  if (forms.size === 0) return null;
  const arrivals: QueuedAction[] = [];
  const change = resolvePendingForms({ forms, spells, party, enemies, queue: () => arrivals, turn: () => turn, rng }, say);
  return change ? { change, enemy: enemies[change.enemyIndex], arrival: arrivals.length > 0 } : null;
}

/** What a form change touches on the Remix machine: the clock and its units, the stagger and ability books, the lists. */
export interface FormTurnParts {
  forms: ReadonlyMap<string, EnemyData>;
  spells: readonly SpellData[];
  party: readonly Character[];
  enemies: readonly EnemyInstance[];
  rng: () => number;
  rules: AtbRules;
  units: ClockUnit[];
  clock: AtbClock;
  staggers: Staggers;
  abilities: AbilityState;
  lists: TurnLists;
}

/**
 * A form reached by `action` changes now (the classic rule); `turn` is the actor's count of turns. The new form takes
 * its own pace, loses Haste, Slow and a stagger's mark, and with an arrival turn goes to the head of the queue with a
 * full gauge.
 */
export function formTurn(p: FormTurnParts, action: StagedAction, turn: number): void {
  const say = (text: string): void => { action.messages.push({ text }); };
  const fc = changeForm(p.forms, p.spells, p.party, p.enemies, turn, p.rng, say);
  if (!fc) return;
  const id = fc.enemy.id, unit = p.units.find((u) => u.id === id);
  action.formChange = fc.change;
  if (unit) unit.pace = enemyPace(fc.enemy.data, p.rules);
  p.clock.clearSpeed(id);
  if (p.staggers.drop(id)) p.lists.waiting.delete(id);
  p.abilities.drop(id);   // a new form: Break's stacks do not carry over
  if (!fc.arrival) return;
  p.lists.pull(id);
  p.clock.set(id, 1);
  p.lists.waiting.add(id);
  p.staggers.protect(id);   // an arrival turn cannot be staggered
  p.lists.queue.unshift({ id, isEnemy: true });
}
