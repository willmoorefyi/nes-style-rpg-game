/**
 * The knight's guard (docs/REMIX_ABILITIES_PLAN.md 6.3, 11): Cover, a passive, and Sentinel. Both move an enemy's
 * single-target strike from an ally to the knight; the slam's second target and spells are never moved.
 */
import type { RemixAbility } from '../../../types/remix.js';
import type { BattleCommand } from '../../BattleCommands.js';
import type { ActionDeps } from '../remixActions.js';
import { one, type Played } from '../remixPlayed.js';

/** Sentinel: the mark goes up; it ends when the knight's next turn takes the stage. It costs the turn. */
export function sentinel(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId);
  if (!hero) return one('lost');
  d.marks.sentinel(cmd.actorId, ability.taken ?? 1);
  d.say(`${hero.name} stands guard.`);
  return one('single');
}

/** A passive has no command; one that arrives loses the turn. */
export function passive(d: ActionDeps): Played {
  d.say('Nothing happens.');
  return one('lost');
}

/**
 * Who takes an enemy's single-target strike aimed at `targetId`: a Sentinel (always), else a hero with Cover when the
 * target is under the record's threshold and the roll lands, else the target. The guard is alive, able to act and not
 * the target. One roll per strike.
 */
export function guardFor(d: ActionDeps, targetId: string): string {
  const target = d.partyById.get(targetId);
  if (!target || target.currentHp <= 0) return targetId;
  const able = (id: string): boolean => {
    const c = d.partyById.get(id);
    return !!c && id !== targetId && c.currentHp > 0 && !c.statusTracker.isHelpless() && !c.statusTracker.has('stone');
  };
  let guard = [...d.partyById.keys()].find((id) => able(id) && d.marks.isSentinel(id));
  if (!guard) {
    for (const [id, c] of d.partyById) {
      const cover = d.abilities.of(c.classData.id).find((a) => a.effect === 'cover');
      if (!cover || !able(id) || target.currentHp >= target.maxHp * (cover.threshold ?? 0)) continue;
      if (d.rng() < (cover.chance ?? 0)) guard = id;
      break;
    }
  }
  if (guard) d.say(`${d.partyById.get(guard)!.name} covers ${target.name}!`);
  return guard ?? targetId;
}
