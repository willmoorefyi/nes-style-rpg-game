/**
 * An `ability` command in a Remix battle (docs/REMIX_ABILITIES_PLAN.md 6.2): the gates every ability shares (the
 * record, the hero's class, the cooldown), then the effect's own function (`abilities/<effect>.ts`), then the cooldown.
 */
import type { AbilityEffect, RemixAbility } from '../../types/remix.js';
import type { BattleCommand } from '../BattleCommands.js';
import { breakStrike } from './abilities/break.js';
import { burst, focus } from './abilities/focus.js';
import { passive, sentinel } from './abilities/guard.js';
import { rage } from './abilities/rage.js';
import { shout } from './abilities/shout.js';
import type { ActionDeps } from './remixActions.js';
import { one, type Played } from './remixPlayed.js';

export type AbilityRun = (d: ActionDeps, cmd: BattleCommand, ability: RemixAbility) => Played;
const EFFECTS: Record<AbilityEffect, AbilityRun> = { break: breakStrike, shout, cover: passive, sentinel, rage, focus, burst };

export function resolveAbility(d: ActionDeps, cmd: BattleCommand): Played {
  const hero = d.partyById.get(cmd.actorId), ability = d.abilities.byId(cmd.abilityId);
  if (!hero || !ability || !ability.classes.includes(hero.classData.id)) { d.say('Nothing happens.'); return one('lost'); }
  if (d.abilities.turnsLeft(cmd.actorId, ability.id) > 0) { d.say('Not ready.'); return one('lost'); }
  const played = EFFECTS[ability.effect](d, cmd, ability);
  d.abilities.used(cmd.actorId, ability);
  return ability.recovery && !played.next ? { ...played, next: { factor: ability.recovery } } : played;
}

/** Why `heroId` cannot use the ability now (the menu greys the row and shows this), or null: it can. */
export function abilityBlock(d: Pick<ActionDeps, 'abilities' | 'marks'>, heroId: string, ability: RemixAbility): string | null {
  const left = d.abilities.turnsLeft(heroId, ability.id);
  if (left > 0) return `${left}T`;
  if (ability.effect === 'burst' && d.marks.focusStacks(heroId) < 1) return '-';
  if (ability.effect === 'focus' && d.marks.focusStacks(heroId) >= (ability.stacks ?? 1)) return '-';
  return ability.effect === 'rage' && d.marks.isRaging(heroId) ? '-' : null;
}
