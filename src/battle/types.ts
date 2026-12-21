/**
 * The battle's shared records (pass TD, docs/TECH_DEBT_PLAN.md W2): a leaf of types, so that the helpers of
 * BattleStateMachine.ts need not import their types from it. BattleStateMachine.ts re-exports them.
 */
import type { EnemyData } from '../types/index.js';
import type { AIBehavior } from './AIBehavior.js';
import type { BattleCommand } from './BattleCommands.js';
import type { FormState } from './bossForms.js';
import type { StatusTracker } from './StatusEffects.js';

export interface EnemyInstance extends FormState {
  id: string;
  data: EnemyData;
  currentHp: number;
  status: StatusTracker;
  /** Battle-only buff/debuff tracking (e.g., evade: -20 from LOCK) */
  buffs: Map<string, number>;
  /** Display name with suffix for duplicates (e.g., "Goblin A") — use for messages */
  displayName: string;
  /** Optional AI behavior — if set, used instead of default random targeting */
  aiBehavior?: AIBehavior;
  /** Tracks which boss phase thresholds have been crossed (one-way) */
  crossedPhases?: Set<number>;
}

export interface DamageEvent {
  targetId: string;
  damage: number;
  isHeal: boolean;
  isCrit: boolean;
  spellElement?: string;
}

export interface QueuedAction {
  combatantId: string;
  command: BattleCommand;
  isEnemy: boolean;
}
