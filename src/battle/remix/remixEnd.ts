/**
 * The end of a Remix battle: the result and its line. The rewards are the classic ones (the enemies' XP and gold under
 * the Boosts, the XP shared among the living).
 */
import { scaleReward } from '../../core/Boosts.js';
import type { BattleMessage } from '../ActionResolution.js';
import type { BattleOutcome, BattleResult } from '../BattleStateMachine.js';
import { xpShare } from '../Rewards.js';
import type { EnemyInstance } from '../types.js';

export function battleEnd(outcome: BattleOutcome, enemies: readonly EnemyInstance[], living: number,
  boosts: { gold: number; xp: number } = { gold: 1, xp: 1 }): { result: BattleResult; messages: BattleMessage[] } {
  if (outcome === 'victory') {
    const xp = scaleReward(enemies.reduce((s, e) => s + e.data.xpReward, 0), boosts.xp);
    const gold = scaleReward(enemies.reduce((s, e) => s + e.data.goldReward, 0), boosts.gold);
    const share = xpShare(xp, living);
    return { result: { victory: true, xpReward: xp, xpPerMember: share, goldReward: gold }, messages: [{ text: `Victory! ${share} XP each, ${gold} Gold.` }] };
  }
  return { result: { victory: false, escaped: outcome === 'escaped', xpReward: 0, xpPerMember: 0, goldReward: 0 },
    messages: outcome === 'defeat' ? [{ text: 'Game Over...' }] : [] };
}
