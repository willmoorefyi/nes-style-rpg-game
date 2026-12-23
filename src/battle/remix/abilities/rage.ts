/**
 * Rage (docs/REMIX_ABILITIES_PLAN.md 6.3, 12.13): a toggle for the battle, ended by a fall. The berserker's strikes
 * deal `attack`, it takes `taken`, and its turns play by themselves: the machine queues a Fight on a random living
 * enemy when its gauge fills, in place of the menu. It costs the turn it starts.
 */
import type { RemixAbility } from '../../../types/remix.js';
import type { BattleCommand } from '../../BattleCommands.js';
import type { EnemyInstance } from '../../types.js';
import type { ActionDeps } from '../remixActions.js';
import { one, type Played } from '../remixPlayed.js';

export function rage(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId);
  if (!hero || d.marks.isRaging(cmd.actorId)) { d.say('Nothing happens.'); return one('lost'); }
  d.marks.rage(cmd.actorId, ability.attack ?? 1, ability.taken ?? 1);
  d.say(`${hero.name} rages!`);
  return one('single');
}

/** A raging hero's turn: Fight on a random living enemy (a target that falls while it waits moves as any Fight's). */
export function rageCommand(heroId: string, enemies: readonly EnemyInstance[], rng: () => number): BattleCommand | null {
  const living = enemies.filter((e) => e.currentHp > 0);
  return living.length ? { type: 'fight', actorId: heroId, targetId: living[Math.floor(rng() * living.length)].id } : null;
}
