/**
 * Shout (docs/REMIX_ABILITIES_PLAN.md 6.3, 16): every living ally's hit % rises by `hit` and its strikes deal `power`
 * times their damage for `turns` of its own turns.
 * Each living enemy is shaken `fear` of the time, and a shaken one rolls fear as the FEAR spell does (the classic
 * status roll and its protection); the others are unaffected. It costs the turn.
 */
import type { RemixAbility } from '../../../types/remix.js';
import type { BattleCommand } from '../../BattleCommands.js';
import { applyMoraleSpell } from '../../SpellStatus.js';
import type { ActionDeps } from '../remixActions.js';
import { one, type Played } from '../remixPlayed.js';

export function shout(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId);
  if (!hero) return one('lost');
  d.say(`${hero.name} shouts!`);
  for (const [id, ally] of d.partyById) if (ally.currentHp > 0) d.abilities.raiseAim(id, ability.hit ?? 0, ability.power ?? 1, ability.turns ?? 1);
  const fear = d.spells.find((s) => s.effect === 'debuff_morale');
  for (const e of d.enemies) {
    if (e.currentHp <= 0) continue;
    if (fear && d.rng() < (ability.fear ?? 0)) applyMoraleSpell({ rng: d.rng, addMessage: d.say }, fear, [e]);
    else d.say(`${e.displayName} is unaffected.`);
  }
  return one('all');
}
