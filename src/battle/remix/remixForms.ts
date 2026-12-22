/**
 * Step B6 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 8; docs/REMIX_MODE_PLAN.md 4.7): a boss's form chain under ATB. The classic
 * rules (src/battle/bossForms.ts: one HP pool, the floors, a form changed right after the action that reached it, the
 * arrival turn) on the Remix machine's lists: no queued enemy command exists to choose again (an enemy chooses when it
 * takes the stage), and the arrival turn is the new form at the head of the action queue.
 */
import type { Character } from '../../entities/Character.js';
import type { EnemyData, SpellData } from '../../types/index.js';
import { resolvePendingForms, type FormChangeResult } from '../bossForms.js';
import type { EnemyInstance, QueuedAction } from '../types.js';

export interface RemixFormChange { change: FormChangeResult; enemy: EnemyInstance; arrival: boolean }

/** Change the form of an enemy that reached its form phase (one a call); `say` gets a phase line that has no interlude. */
export function changeForm(forms: ReadonlyMap<string, EnemyData>, spells: readonly SpellData[], party: readonly Character[],
  enemies: readonly EnemyInstance[], turn: number, rng: () => number, say: (text: string) => void): RemixFormChange | null {
  if (forms.size === 0) return null;
  const arrivals: QueuedAction[] = [];
  const change = resolvePendingForms({ forms, spells, party, enemies, queue: () => arrivals, turn: () => turn, rng }, say);
  return change ? { change, enemy: enemies[change.enemyIndex], arrival: arrivals.length > 0 } : null;
}
