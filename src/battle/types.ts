/**
 * The battle's shared records (pass TD, docs/TECH_DEBT_PLAN.md W2): a leaf of types, so that the helpers of
 * BattleStateMachine.ts need not import their types from it. BattleStateMachine.ts re-exports them.
 */
import type { EnemyData } from '../types/index.js';
import type { AIBehavior } from './AIBehavior.js';
import type { BattleCommand } from './BattleCommands.js';
import type { Character } from '../entities/Character.js';
import type { BattleMessage } from './ActionResolution.js';
import type { FormChangeResult, FormState } from './bossForms.js';
import type { PresentHold } from './StatusTick.js';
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
  /** Plan E13: set on a two-weapon Fight's events (the strike that made it), so the view shows each on its hand's step. */
  hand?: 'main' | 'off';
}

export interface QueuedAction {
  combatantId: string;
  command: BattleCommand;
  isEnemy: boolean;
}

/** What one executed action did: its lines, its damage events, and whether a physical attack missed. */
export interface ActionResult {
  done: boolean;
  messages: BattleMessage[];
  damageEvents: DamageEvent[];
  /** True when the action was a fight that missed its target (the battle view shows a grey "Miss"). */
  missed: boolean;
  /** The spell or item the action used (ids; the battle view picks its effect by these, never by message text). */
  spellId?: string; itemId?: string;
  /** Re-test A, D: changes the view shows only once their line is up (a wake, end-of-turn poison). */
  holds?: PresentHold[];
  /** A boss form change right after this action (CHAOS_FORMS_PLAN 2.2 item 3): the view plays its interlude. */
  formChange?: FormChangeResult;
}

export interface NextActionInfo {
  actorId: string;
  actorName: string;
  actionType: string;
  /** The (resolved, living) target's battle id: the view finds its sprite by this, never by name (B2/B6). */
  targetId?: string;
  targetName?: string;
  /** The spell's display name (FIRE), not its id (B3); `spellId` / `itemId` are the ids. */
  spellName?: string; spellId?: string; itemId?: string;
  /** The item's display name (Potion) (B3). */
  itemName?: string;
  /** Remix: the ability's menu name (an `ability` action). */
  abilityName?: string;
  /** U15: a spell that hits every enemy (the turn list reads `>All`). */
  allTargets?: boolean;
  /** A magic action whose caster is silenced: the view announces an attempt, not a cast (the spell fizzles, B8). */
  silenced?: boolean;
}

/**
 * What the battle's display modules read of a battle machine (docs/REMIX_ATB_CORE_PLAN.md 3): the classic
 * BattleStateMachine and the Remix machine both provide it, so the sprites, panels, targeting and numbers serve both.
 */
export interface BattleView {
  readonly allParty: Character[];
  readonly allEnemies: EnemyInstance[];
  readonly livingEnemies: EnemyInstance[];
  /** The action about to play, or null (the display manager asks for the colossus view). */
  peekNextAction(): NextActionInfo | null;
}
