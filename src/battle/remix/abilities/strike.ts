/**
 * What the striking abilities share (abilities steps A4, A5): the fill that follows a strike with a recovery on top of
 * the weapon's own, and the weapon families an ability may need in hand.
 */
import type { Character } from '../../../entities/Character.js';
import type { RemixAbility } from '../../../types/remix.js';
import type { NextFill } from '../AtbClock.js';
import type { ActionDeps } from '../remixActions.js';
import { fillAfterFight } from '../remixFight.js';

/** Guns: the families Steady's shot is fired with. */
export const GUNS: readonly string[] = ['gun', 'musket', 'pistol'];

/** The fill after the hero's weapon strike, slowed by the ability's `recovery` (a reload's pace, or a recovery factor). */
export function fillAfterStrike(d: Pick<ActionDeps, 'rules' | 'battle'>, hero: Character, ability: RemixAbility): NextFill | undefined {
  const weapon = fillAfterFight(hero.getEquipped('weapon'), hero.stats.agility, d.rules, d.battle), slow = ability.recovery ?? 1;
  if (slow === 1) return weapon;
  return weapon?.pace ? { ...weapon, pace: weapon.pace / slow } : { factor: (weapon?.factor ?? 1) * slow };
}

/** The hero holds a weapon of a family the ability needs (an ability with no `families` needs none). */
export function holdsFamily(hero: Character | undefined, ability: RemixAbility): boolean {
  const family = hero?.getEquipped('weapon')?.family;
  return !ability.families || (!!family && ability.families.includes(family));
}
