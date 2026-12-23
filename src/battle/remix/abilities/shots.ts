/**
 * The ranged lines (docs/REMIX_ABILITIES_PLAN.md 7): Aim (a strike that cannot miss and ignores evade and the rows),
 * Barrage (several weaker strikes, each on a random living enemy), Steady (the next shot ignores armour) and Rounds
 * (an element on the shots, paid from the class's pool).
 */
import type { RemixAbility } from '../../../types/remix.js';
import type { BattleCommand } from '../../BattleCommands.js';
import type { ActionDeps } from '../remixActions.js';
import { executeRemixAttack, remixHits, STAGGERED } from '../remixFight.js';
import { one, type Played } from '../remixPlayed.js';
import { fillAfterStrike, holdsFamily } from './strike.js';

const WRONG_WEAPON = 'Not with this weapon.';

export function aim(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId), target = d.enemies.find((e) => e.id === cmd.targetId);
  if (!hero || !target || target.currentHp <= 0) { d.say('No target.'); return one('lost'); }
  if (!holdsFamily(hero, ability)) { d.say(WRONG_WEAPON); return one('lost'); }
  const key = executeRemixAttack(d.hit, cmd.actorId, target.id, (ability.power ?? 1) * d.marks.strike(cmd.actorId, false), d.battle?.stagger?.pierce,
    { ...d.abilities.strike(cmd.actorId, target.id), sure: true });
  if (key && target.currentHp > 0 && d.stagger(target.id)) d.say(STAGGERED);
  return { kind: 'heroFight', hits: remixHits(hero, target), next: fillAfterStrike(d, hero, ability) };
}

export function barrage(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId);
  if (!hero) return one('lost');
  if (!holdsFamily(hero, ability)) { d.say(WRONG_WEAPON); return one('lost'); }
  let landed = 0;
  for (let i = 0; i < (ability.strikes ?? 1); i++) {
    const living = d.enemies.filter((e) => e.currentHp > 0);
    if (living.length === 0) break;
    const target = living[Math.floor(d.rng() * living.length)];
    const before = target.currentHp;
    const key = executeRemixAttack(d.hit, cmd.actorId, target.id, d.rows.heroStrike(cmd.actorId, target, true) * (ability.power ?? 1) * d.marks.strike(cmd.actorId, false),
      d.battle?.stagger?.pierce, d.abilities.strike(cmd.actorId, target.id));
    if (target.currentHp < before) landed++;
    if (key && target.currentHp > 0 && d.stagger(target.id)) d.say(STAGGERED);
  }
  const next = fillAfterStrike(d, hero, ability);
  return landed > 0 ? { kind: 'heroFight', hits: ability.strikes ?? 1, next } : { ...one('lost'), next };
}

/** Steady: the mark goes up for the hero's next shot. It costs the turn; the next gauge starts part-way. */
export function steady(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId);
  if (!hero) return one('lost');
  if (!holdsFamily(hero, ability)) { d.say(WRONG_WEAPON); return one('lost'); }
  d.marks.steady(cmd.actorId, ability.power ?? 1);
  d.say(`${hero.name} steadies.`);
  return { ...one('lost'), next: { start: ability.start ?? 0 } };
}

/** Rounds: the picked element rides on the hero's shots from now on. It costs the turn and `cost` of the pool. */
export function rounds(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId), element = cmd.abilityChoice, cost = ability.cost ?? 0;
  if (!hero || !element || !ability.choices?.includes(element)) { d.say('Nothing happens.'); return one('lost'); }
  if (!holdsFamily(hero, ability)) { d.say(WRONG_WEAPON); return one('lost'); }
  if (hero.mp < cost) { d.say(`${hero.name} has too little ${hero.classData.mp?.name ?? 'MP'}!`); return one('lost'); }
  hero.mp = hero.mp - cost;
  d.abilities.loadRounds(cmd.actorId, element);
  d.say(`${hero.name} loads ${element} rounds.`);
  return one('single');
}
