/**
 * Step B2 (docs/REMIX_BATTLE_PLAN.md 2.2): a weapon's family rule written onto its Remix record: the stat its attack
 * adds, the armour it passes, its recovery and its reload. A piece's own field wins over its family's.
 */
import type { ItemData } from '../../types/index.js';
import type { RemixBattleRules } from '../../types/remix.js';

export function withFamily(item: ItemData, battle: RemixBattleRules | undefined): ItemData {
  const rule = item.type === 'weapon' && battle ? battle.families[item.family ?? ''] : undefined;
  if (!rule || !battle) return item;
  const stat = item.attackStat ?? rule.stat;
  const pierce = item.piercePct ?? rule.pierce;
  const recovery = item.recovery ?? rule.recovery;
  const reload = item.reload ?? rule.reload;
  return {
    ...item,
    ...(stat ? { attackStat: stat } : {}),
    ...(stat === 'fixed' ? { accuracyK: battle.accuracyK } : {}),
    ...(stat === 'finesse' ? { finesseAgility: battle.finesseAgility } : {}),
    ...(pierce ? { piercePct: pierce } : {}),
    ...(recovery ? { recovery } : {}),
    ...(reload ? { reload } : {}),
  };
}
