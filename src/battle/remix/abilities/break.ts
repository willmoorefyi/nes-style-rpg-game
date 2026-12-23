/**
 * Break (docs/REMIX_ABILITIES_PLAN.md 6.3): a strike at `power`; when it lands on a living target, the target's armour
 * loses a share of its own armour points per stack, up to `stacks`, for the battle. The strike meets the armour as it
 * stood before this Break. The weapon's recovery follows, as after a Fight.
 */
import type { RemixAbility } from '../../../types/remix.js';
import type { BattleCommand } from '../../BattleCommands.js';
import type { ActionDeps } from '../remixActions.js';
import { one, type Played } from '../remixPlayed.js';
import { executeRemixAttack, fillAfterFight, remixHits, STAGGERED } from '../remixFight.js';

export function breakStrike(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId), target = d.enemies.find((e) => e.id === cmd.targetId);
  if (!hero || !target || target.currentHp <= 0) { d.say('No target.'); return one('lost'); }
  const ranged = hero.getEquipped('weapon')?.reach === 'ranged';
  const key = executeRemixAttack(d.hit, cmd.actorId, target.id, d.rows.heroStrike(cmd.actorId, target, ranged) * (ability.power ?? 1) * d.marks.strike(cmd.actorId, false),
    d.battle?.stagger?.pierce, d.abilities.strike(cmd.actorId, target.id));
  const next = fillAfterFight(hero.getEquipped('weapon'), hero.stats.agility, d.rules, d.battle);
  if (d.missed()) return { ...one('lost'), next };
  if (target.currentHp > 0) {
    const stacks = d.abilities.breakArmour(target.id, ability);
    d.say(`${target.displayName}'s armour breaks! (${stacks})`);
    if (key && d.stagger(target.id)) d.say(STAGGERED);
  }
  return { kind: 'heroFight', hits: remixHits(hero, target), next };
}
