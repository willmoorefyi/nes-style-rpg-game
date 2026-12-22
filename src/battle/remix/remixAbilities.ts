/**
 * An `ability` command in a Remix battle (docs/REMIX_ABILITIES_PLAN.md 6.2): the gates every ability shares (the
 * record, the hero's class, the cooldown), then the effect's own function (`abilities/<effect>.ts`), then the cooldown.
 */
import type { AbilityEffect, RemixAbility } from '../../types/remix.js';
import type { BattleCommand } from '../BattleCommands.js';
import { breakStrike } from './abilities/break.js';
import { shout } from './abilities/shout.js';
import type { ActionDeps } from './remixActions.js';
import { one, type Played } from './remixPlayed.js';

export type AbilityRun = (d: ActionDeps, cmd: BattleCommand, ability: RemixAbility) => Played;
const EFFECTS: Record<AbilityEffect, AbilityRun> = { break: breakStrike, shout };

export function resolveAbility(d: ActionDeps, cmd: BattleCommand): Played {
  const hero = d.partyById.get(cmd.actorId), ability = d.abilities.byId(cmd.abilityId);
  if (!hero || !ability || !ability.classes.includes(hero.classData.id)) { d.say('Nothing happens.'); return one('lost'); }
  if (d.abilities.turnsLeft(cmd.actorId, ability.id) > 0) { d.say('Not ready.'); return one('lost'); }
  const played = EFFECTS[ability.effect](d, cmd, ability);
  d.abilities.used(cmd.actorId, ability);
  return ability.recovery && !played.next ? { ...played, next: { factor: ability.recovery } } : played;
}
