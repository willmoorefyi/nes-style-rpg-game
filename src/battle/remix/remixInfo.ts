/**
 * A staged Remix action as the display modules read one (docs/REMIX_ATB_CORE_PLAN.md 2, "re-made": the next-action
 * description for the presenter): the classic `NextActionInfo` and `ActionResult` shapes, so the effects, the numbers
 * and the sounds written for the classic battle play a Remix action unchanged. Pure.
 */
import type { SpellData } from '../../types/index.js';
import { ItemRegistry } from '../../data/ItemRegistry.js';
import type { ActionResult, BattleView, NextActionInfo } from '../types.js';
import type { StagedAction } from './remixTurn.js';

const index = (id: string): number => Number(id.split('_')[1]);

/** The name a battle id shows (a hero's name, an enemy's display name). */
export function nameOf(view: Pick<BattleView, 'allParty' | 'allEnemies'>, id: string): string | undefined {
  return id.startsWith('party_') ? view.allParty[index(id)]?.name : view.allEnemies[index(id)]?.displayName;
}

/** What the action was, for the presenter: a lost turn reads `skip`. */
export function actionInfo(action: StagedAction, view: Pick<BattleView, 'allParty' | 'allEnemies'>, spells: readonly SpellData[]): NextActionInfo {
  const cmd = action.command;
  const info: NextActionInfo = { actorId: action.actorId, actorName: nameOf(view, action.actorId) ?? 'Unknown', actionType: cmd ? cmd.type : 'skip' };
  if (!cmd) return info;
  if (cmd.targetId) Object.assign(info, { targetId: cmd.targetId, targetName: nameOf(view, cmd.targetId) });
  const spell = cmd.spellId ? spells.find((s) => s.id === cmd.spellId) : undefined;
  if (cmd.spellId) Object.assign(info, { spellId: cmd.spellId, spellName: spell?.name ?? cmd.spellId });
  if (spell?.targeting === 'all') info.allTargets = true;
  if (cmd.itemId) Object.assign(info, { itemId: cmd.itemId, itemName: ItemRegistry.getItem(cmd.itemId)?.name ?? cmd.itemId });
  if (cmd.abilityId) info.abilityName = action.abilityName ?? cmd.abilityId;
  if (cmd.viaItem) info.itemName = ItemRegistry.getItem(cmd.viaItem)?.name ?? cmd.viaItem;
  return info;
}

/** The action's outcome in the classic result shape (never `done`: a Remix battle has no rounds). */
export function actionResult(action: StagedAction): ActionResult {
  const { spellId, itemId } = action.command ?? {};
  return { done: false, messages: action.messages, damageEvents: action.damageEvents, missed: action.missed,
    ...(spellId ? { spellId } : {}), ...(itemId ? { itemId } : {}) };
}
