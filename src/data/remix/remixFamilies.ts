/**
 * Step B2 (docs/REMIX_BATTLE_PLAN.md 2.2): a weapon's family rule written onto its Remix record: the stat its attack
 * adds, the armour it passes, its recovery and its reload. A piece's own field wins over its family's.
 */
import type { ItemData } from '../../types/index.js';
import type { RemixBattleRules, RemixFamilyRule } from '../../types/remix.js';

export function withFamily(item: ItemData, battle: RemixBattleRules | undefined): ItemData {
  if (!battle) return item;
  const marked = withMarks(item, battle);
  const rule = item.type === 'weapon' ? battle.families[item.family ?? ''] : undefined;
  return rule ? withRule(marked, rule, battle) : marked;
}

/** Step B3b: the enchanted mark (a listed id) and the type a family is strong against. */
function withMarks(item: ItemData, battle: RemixBattleRules): ItemData {
  const enchanted = item.enchanted ?? (battle.enchanted.includes(item.id) || undefined);
  const vs = item.bonusVsType ?? (item.type === 'weapon' ? battle.bonusVsType?.[item.family ?? ''] : undefined);
  return enchanted || vs ? { ...item, ...(enchanted ? { enchanted } : {}), ...(vs ? { bonusVsType: vs } : {}) } : item;
}

function withRule(item: ItemData, rule: RemixFamilyRule, battle: RemixBattleRules): ItemData {
  const stat = item.attackStat ?? rule.stat;
  const pierce = item.piercePct ?? rule.pierce;
  const recovery = item.recovery ?? rule.recovery;
  const reload = item.reload ?? rule.reload;
  const reach = item.reach ?? rule.reach;
  return {
    ...item,
    ...(stat ? { attackStat: stat } : {}),
    ...(stat === 'fixed' ? { accuracyK: battle.accuracyK } : {}),
    ...(stat === 'finesse' ? { finesseAgility: battle.finesseAgility } : {}),
    ...(pierce ? { piercePct: pierce } : {}),
    ...(recovery ? { recovery } : {}),
    ...(reload ? { reload } : {}),
    ...(reach ? { reach } : {}),
  };
}
