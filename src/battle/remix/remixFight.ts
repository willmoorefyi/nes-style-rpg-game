/**
 * Step B2: a hero's Fight and damage spell in a Remix battle (the formulas of `remixDamage.ts` on the battle's own
 * objects), and what the Fight leaves on the hero's gauge: a weapon's recovery, a gun's or crossbow's reload.
 */
import type { Character } from '../../entities/Character.js';
import type { ItemData, SpellData } from '../../types/index.js';
import type { AtbRules, RemixBattleRules } from '../../types/remix.js';
import type { BattleCommand } from '../BattleCommands.js';
import { enemyEvade, HIT_MULT, hitsUnder, partyAttack, partyCrit, partyHitPercent, partyHits, strikeTraits } from '../CombatStats.js';
import type { PhysicalResult } from '../DamageFormula.js';
import { setEnemyHp } from '../enemyHp.js';
import { attackLine, STRONG_ATTACK, STRONG_HIT, strongAgainst } from '../PhysicalAttack.js';
import type { PhysicalHitDeps } from '../physicalHit.js';
import type { EnemyInstance } from '../types.js';
import { applyWeaponTraits, weaponPierce } from '../weaponTraits.js';
import type { NextFill } from './AtbClock.js';
import { armourMet, remixPhysical, remixSpellDamage } from './remixDamage.js';

/** The hits a hero's Fight rolls against `target` (a strong strike's raised hit% gives its own count, as in Classic). */
export function remixHits(actor: Character, target: EnemyInstance): number {
  const weapon = actor.getEquipped('weapon');
  if (weapon?.attackStat === 'fixed' || !strongAgainst(strikeTraits(actor), target)) return partyHits(actor);
  return hitsUnder(1 + Math.floor(Math.max(0, partyHitPercent(actor) + STRONG_HIT) / 32), actor.getBuffAmount(HIT_MULT));
}

export function resolveRemixAttack(actor: Character, target: EnemyInstance, rng: () => number): PhysicalResult {
  const strong = strongAgainst(strikeTraits(actor), target);
  const weapon = actor.getEquipped('weapon');
  const armour = (target.data.armour ?? 0) + (target.buffs.get('defense') ?? 0);
  return remixPhysical(
    { attack: partyAttack(actor) + (strong ? STRONG_ATTACK : 0), hitPercent: partyHitPercent(actor) + (strong ? STRONG_HIT : 0),
      hits: remixHits(actor, target), crit: partyCrit(actor), blind: actor.statusTracker.has('blind') },
    { evade: enemyEvade(target), armour: armourMet(armour, weapon?.piercePct, weaponPierce(weapon)), helpless: target.status.isHelpless(),
      blind: target.status.has('blind') },
    rng,
  );
}

/** A hero's Fight on an enemy: the classic lines and events, the Remix damage, the weapon's traits. */
export function executeRemixAttack(deps: PhysicalHitDeps, actorId: string, targetId: string): void {
  const actor = deps.partyMember(actorId);
  const target = deps.enemies.find((e) => e.id === targetId);
  if (!actor || !target || actor.currentHp <= 0 || target.currentHp <= 0) return;
  const result = resolveRemixAttack(actor, target, deps.rng);
  if (!result.hit) {
    deps.missed();
    deps.say(`${actor.name} missed!`);
    return;
  }
  setEnemyHp(target, Math.max(0, target.currentHp - result.damage));
  deps.say(attackLine(actor.name, target.displayName, result));
  deps.damage({ targetId, damage: result.damage, isHeal: false, isCrit: result.critical });
  applyWeaponTraits(deps, actor, actorId, target, result);
  if (target.currentHp <= 0) deps.say(`${target.displayName} defeated!`);
}

/** A hero's damage spell on an enemy; a cast from a worn item uses the rules' `itemInt`. */
export function remixSpellOn(battle: RemixBattleRules, cmd: BattleCommand, spell: SpellData, caster: Character | undefined,
  enemy: EnemyInstance, rng: () => number): number | undefined {
  if (enemy.data.ward === undefined || !caster) return undefined;
  const int = cmd.viaItem ? battle.itemInt : caster.stats.intelligence;
  return remixSpellDamage(battle.spellPower?.[spell.id] ?? spell.power ?? 20, spell.element, int, battle.intScale,
    { ward: enemy.data.ward, weakness: enemy.data.weakness, resist: enemy.data.resist, elementalProfile: enemy.data.elementalProfile }, rng);
}

/**
 * The fill after a Fight with `weapon` (plan 2 of the system plan). A gun or crossbow reloads: the fill is the piece's,
 * `reload` times the fill of a hero of its stage's reference agility, shortened a little by the wielder's agility.
 * Any other weapon's recovery is a factor on the hero's own fill. Undefined: a normal fill.
 */
export function fillAfterFight(weapon: ItemData | null, agility: number, rules: AtbRules, battle: RemixBattleRules | undefined): NextFill | undefined {
  if (!battle) return undefined;
  if (!weapon) return factorFill(battle.families.unarmed?.recovery);
  if (weapon.reload) {
    const ref = rules.ref[weapon.stage ?? 1] ?? rules.ref[1];
    const k = battle.reloadAgility;
    return { pace: (ref ** rules.paceExp / weapon.reload) * ((100 + k * agility) / (100 + k * ref)) };
  }
  return factorFill(weapon.recovery);
}
const factorFill = (factor: number | undefined): NextFill | undefined => (factor && factor !== 1 ? { factor } : undefined);
