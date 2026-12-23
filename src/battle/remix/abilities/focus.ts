/**
 * Focus and Burst (docs/REMIX_ABILITIES_PLAN.md 6.3, 12.11). Focus banks a stack and its next gauge starts part-way;
 * the monk's next Fight spends the bank (`BattleMarks.strike`). While a stack is banked the hero takes more, and each
 * enemy hit that takes HP takes a stack. Burst spends every stack on one strike.
 */
import type { RemixAbility } from '../../../types/remix.js';
import type { BattleCommand } from '../../BattleCommands.js';
import type { ActionDeps } from '../remixActions.js';
import { executeRemixAttack, fillAfterFight, remixHits, STAGGERED } from '../remixFight.js';
import { one, type Played } from '../remixPlayed.js';

export function focus(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId);
  if (!hero) return one('lost');
  const stacks = d.marks.focus(cmd.actorId, ability.stacks ?? 1, ability.power ?? 0, ability.taken ?? 1);
  d.say(`${hero.name} focuses. (${stacks})`);
  return { ...one('lost'), next: { start: ability.start ?? 0 } };
}

export function burst(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId), target = d.enemies.find((e) => e.id === cmd.targetId);
  const stacks = d.marks.focusStacks(cmd.actorId);
  if (!hero || !target || target.currentHp <= 0 || stacks < 1) { d.say(stacks < 1 ? 'No focus.' : 'No target.'); return one('lost'); }
  d.marks.spendFocus(cmd.actorId);
  const ranged = hero.getEquipped('weapon')?.reach === 'ranged', mods = d.abilities.strike(cmd.actorId, target.id);
  const factor = d.rows.heroStrike(cmd.actorId, target, ranged) * (1 + (ability.power ?? 1) * stacks) * d.marks.strike(cmd.actorId, false);
  const key = executeRemixAttack(d.hit, cmd.actorId, target.id, factor, d.battle?.stagger?.pierce, mods);
  const weapon = fillAfterFight(hero.getEquipped('weapon'), hero.stats.agility, d.rules, d.battle);
  const next = weapon?.pace ? weapon : { factor: (weapon?.factor ?? 1) * (ability.recovery ?? 1) };
  if (d.missed()) return { ...one('lost'), next };
  if (key && target.currentHp > 0 && d.stagger(target.id)) d.say(STAGGERED);
  return { kind: 'heroFight', hits: remixHits(hero, target), next };
}
