/**
 * Plan E13 of docs/REMIX_ATTACK_PLAN.md (D-RX36, D-RG10): the off hand's strike in a Remix Fight. A two-weapon class
 * (access.yaml `offhand`) with a weapon in its off-hand slot, on a `place: dual` move, strikes a second time with that
 * weapon: its own attack, hit, crit, traits and the class's rule for its family, the damage under
 * `rules.offhand.strike`. The second strike is a Fight of its own (its own roll, line and damage event) by the hero
 * seen with its hands swapped (`offhandStriker`), so every formula reads the second weapon where it reads `weapon`.
 */
import type { Character } from '../../entities/Character.js';
import { offhandEquipped } from '../CombatStats.js';
import type { PhysicalHitDeps } from '../physicalHit.js';

/**
 * `hero` as its off hand strikes, or null when it has no second strike. The same hero in every other respect: its
 * statuses, buffs and HP are read from and written to `hero` itself (a drain heals the hero).
 */
export function offhandStriker(hero: Character): Character | null {
  const getEquipped = offhandEquipped(hero);
  if (!getEquipped) return null;
  return new Proxy(hero, { get: (target, key, receiver) => (key === 'getEquipped' ? getEquipped : Reflect.get(target, key, receiver)) });
}

/** The factor on the off hand's damage (1 for a class without the rule; it never strikes then). */
export const offhandFactor = (hero: Character): number => hero.classData.offhandStrike ?? 1;

/**
 * A Fight's two strikes: `strike` runs once with the battle's own deps (the main hand) and, when `second` is given,
 * once with deps in which the hero is `second` (the off hand). The Fight missed only when every strike did: a strike's
 * own miss still says its line. Each strike's damage events name its hand (`DamageEvent.hand`; a Fight of one strike
 * names none), so the view presents each on its hand's step. Returns each strike's result.
 */
export function strikeBoth<T>(deps: PhysicalHitDeps, heroId: string, second: Character | null, strike: (deps: PhysicalHitDeps, off: boolean) => T): T[] {
  if (!second) return [strike(deps, false)];
  let misses = 0;
  const by = (hand: 'main' | 'off'): PhysicalHitDeps => ({ ...deps, missed: () => { misses += 1; }, damage: (e) => deps.damage({ ...e, hand }) });
  const out = [strike(by('main'), false), strike({ ...by('off'), partyMember: (id) => (id === heroId ? second : deps.partyMember(id)) }, true)];
  if (misses === out.length) deps.missed();
  return out;
}
