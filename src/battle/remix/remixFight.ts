/**
 * Step B2: a hero's Fight and damage spell in a Remix battle (the formulas of `remixDamage.ts` on the battle's own
 * objects), and what the Fight leaves on the hero's gauge: a weapon's recovery, a gun's or crossbow's reload.
 */
import type { Character } from '../../entities/Character.js';
import type { ItemData, SpellData } from '../../types/index.js';
import type { AtbRules, RemixBattleRules, RemixHeroRules } from '../../types/remix.js';
import type { BattleCommand } from '../BattleCommands.js';
import { enemyAccuracy, enemyAttack, enemyCrit, enemyEvade, enemyHits, HIT_MULT, hitsUnder, partyAbsorb, partyEvade, partyMagicDefense, partyAttack, partyCrit, partyHitPercent, partyHits, strikeTraits } from '../CombatStats.js';
import type { PhysicalResult } from '../DamageFormula.js';
import { setEnemyHp } from '../enemyHp.js';
import { applyAttackStatus } from '../attackStatus.js';
import { attackLine, resolveEnemyAttack, STRONG_ATTACK, STRONG_HIT, strongAgainst } from '../PhysicalAttack.js';
import type { PhysicalHitDeps } from '../physicalHit.js';
import type { EnemyInstance } from '../types.js';
import { applyWeaponTraits, weaponPierce } from '../weaponTraits.js';
import type { NextFill } from './AtbClock.js';
import type { StrikeMods } from './remixAbilityState.js';
import { armourMet, remixHeal, remixPhysical, remixSpellDamage } from './remixDamage.js';
import { spellPotency, underPotency } from './remixPotency.js';

/** Step B3b: the piece's family is good against the target's type (a bow against a swift foe): its aim is raised by
 *  the strong bonus's hit, for the land roll only (no extra hit and no attack: the original's bonus doubled an early bow). */
export function typeAim(actor: Character, target: EnemyInstance): number {
  const vs = actor.getEquipped('weapon')?.bonusVsType;
  return vs && vs === target.data.remixType ? STRONG_HIT : 0;
}

/**
 * Step B3b: whether the hero's strike is enchanted (it bites a spectral foe): the weapon or its ammunition has an
 * element, a battle spell, a family bonus that matches the target or the `enchanted` mark; trained bare hands count.
 */
export function enchantedStrike(actor: Character, target: EnemyInstance): boolean {
  const weapon = actor.getEquipped('weapon');
  if (!weapon) return !!actor.classData.unarmedMartial;
  const ammo = actor.getEquipped('shield');
  const pieces = ammo?.ammoFor ? [weapon, ammo] : [weapon];
  return pieces.some((p) => !!p.enchanted || !!p.element || !!p.battleSpell
    || p.bonusVsFamily === 'all' || (!!p.bonusVsFamily && p.bonusVsFamily === target.data.family));
}

/** The hits a hero's Fight rolls against `target` (a strong strike's raised hit% gives its own count, as in Classic). */
export function remixHits(actor: Character, target: EnemyInstance): number {
  const weapon = actor.getEquipped('weapon');
  if (weapon?.attackStat === 'fixed' || !strongAgainst(strikeTraits(actor), target)) return partyHits(actor);
  return hitsUnder(1 + Math.floor(Math.max(0, partyHitPercent(actor) + STRONG_HIT) / 32), actor.getBuffAmount(HIT_MULT));
}

/** Added to a roll out of 200 that must succeed (Aim's land roll, Assassinate's critical). */
const SURE = 1000;

/** The Fight's roll; `through`: the target is spectral and the strike was not enchanted, so only a share landed. */
export function resolveRemixAttack(actor: Character, target: EnemyInstance, rng: () => number, mods?: StrikeMods): PhysicalResult & { through: boolean } {
  const strong = strongAgainst(strikeTraits(actor), target);
  const weapon = actor.getEquipped('weapon');
  // abilities step A4: Break's stacks take a share of the copy's own armour; Shout adds to the aim
  const armour = (target.data.armour ?? 0) * (mods?.armour ?? 1) + (target.buffs.get('defense') ?? 0);
  const rolled = remixPhysical(
    { attack: partyAttack(actor) + (strong ? STRONG_ATTACK : 0), hitPercent: partyHitPercent(actor) + (strong ? STRONG_HIT : 0) + typeAim(actor, target) + (mods?.hit ?? 0) + (mods?.sure ? SURE : 0),
      hits: remixHits(actor, target), crit: mods?.crit ? SURE : partyCrit(actor), blind: !mods?.sure && actor.statusTracker.has('blind') },
    { evade: mods?.sure ? 0 : enemyEvade(target), armour: armourMet(armour, weapon?.piercePct, weaponPierce(weapon)), helpless: target.status.isHelpless(),
      blind: target.status.has('blind') },
    rng,
  );
  const through = rolled.hit && target.data.physical !== undefined && !enchantedStrike(actor, target) && !mods?.element;
  return { ...rolled, through, damage: through ? Math.max(1, Math.floor(rolled.damage * (target.data.physical ?? 1))) : rolled.damage };
}

/** Step B4 (system plan 5): the strike is the key of the target's type, or met its elemental weakness. */
export function keyStrike(actor: Character, target: EnemyInstance, pierce = 0.6): boolean {
  const traits = strikeTraits(actor), type = target.data.remixType;
  if (traits?.element && strongAgainst({ element: traits.element }, target)) return true;
  if (type === 'armoured') return (actor.getEquipped('weapon')?.piercePct ?? 0) >= pierce;
  if (type === 'spectral') return enchantedStrike(actor, target);
  return type === 'swift' && typeAim(actor, target) > 0;
}

/** A row's or a formation's factor on a landed strike (a landed hit never falls under 1). */
const scaled = (damage: number, factor: number): number => (factor === 1 ? damage : Math.max(1, Math.floor(damage * factor)));

/**
 * A hero's Fight on an enemy: the classic lines and events, the Remix damage, the weapon's traits. `factor`: the rows'
 * (step B4). Returns whether the strike landed as a key strike (the caller staggers the target).
 */
export function executeRemixAttack(deps: PhysicalHitDeps, actorId: string, targetId: string, factor = 1, pierce?: number, mods?: StrikeMods): boolean {
  const actor = deps.partyMember(actorId);
  const target = deps.enemies.find((e) => e.id === targetId);
  if (!actor || !target || actor.currentHp <= 0 || target.currentHp <= 0) return false;
  const rolled = resolveRemixAttack(actor, target, deps.rng, mods);
  if (!rolled.hit) {
    deps.missed();
    deps.say(`${actor.name} missed!`);
    return false;
  }
  // abilities step A5b: an element the strike carries (Rounds) meets the target as a spell's does
  const met = elementMet(mods?.element, target);
  const result = { ...rolled, damage: scaled(rolled.damage, factor * (mods?.damage ?? 1) * (met === 'weak' ? ELEMENT_WEAK : met === 'resist' ? ELEMENT_RESIST : 1)) };
  setEnemyHp(target, Math.max(0, target.currentHp - result.damage));
  deps.say(attackLine(actor.name, target.displayName, result));
  deps.damage({ targetId, damage: result.damage, isHeal: false, isCrit: result.critical });
  if (met) deps.say(met === 'weak' ? WEAK : RESISTED);
  if (result.through) deps.say(PASSES_THROUGH);
  else if (strongAgainst(strikeTraits(actor), target) && strikeTraits(actor)?.element) deps.say(WEAK);
  applyWeaponTraits(deps, actor, actorId, target, result);
  if (target.currentHp <= 0) deps.say(`${target.displayName} defeated!`);
  return met === 'weak' || keyStrike(actor, target, pierce);
}

/** Step B5 (docs/REMIX_HEROES_SIDE_PLAN.md 2.1): an enemy's strike on a hero. The attack (with its buffs) times the
 *  stage's factor, under the hero's armour (absorb times the scale), landing at least `landFloor` of the time. */
export function resolveRemixEnemyAttack(enemy: EnemyInstance, hero: Character, heroes: RemixHeroRules, rng: () => number): PhysicalResult {
  return remixPhysical(
    { attack: Math.floor(enemyAttack(enemy) * (enemy.data.attackScale ?? 1)), hitPercent: enemyAccuracy(enemy.data), hits: enemyHits(enemy),
      crit: enemyCrit(enemy.data), blind: enemy.status.has('blind') },
    { evade: partyEvade(hero), armour: partyAbsorb(hero) * heroes.armourScale, helpless: hero.statusTracker.isHelpless(),
      blind: hero.statusTracker.has('blind'), landFloor: heroes.landFloor },
    rng,
  );
}

/** An enemy's Fight on a hero: the Remix roll when the heroes' rules are loaded (step B5), the rows' factor (step B4);
 *  otherwise the classic attack, line for line. */
export function executeRemixEnemyAttack(deps: PhysicalHitDeps, enemyId: string, targetId: string, factor: number, heroes?: RemixHeroRules): void {
  const enemy = deps.enemies.find((e) => e.id === enemyId);
  const hero = deps.partyMember(targetId);
  if (!enemy || !hero || enemy.currentHp <= 0 || hero.currentHp <= 0) return;
  const rolled = heroes && enemy.data.attackScale !== undefined ? resolveRemixEnemyAttack(enemy, hero, heroes, deps.rng) : resolveEnemyAttack(enemy, hero, deps.rng);
  if (!rolled.hit) {
    deps.missed();
    deps.say(`${enemy.displayName} missed!`);
    return;
  }
  const result = { ...rolled, damage: scaled(rolled.damage, factor) };
  hero.currentHp = hero.currentHp - result.damage;
  deps.say(attackLine(enemy.displayName, hero.name, result));
  deps.damage({ targetId, damage: result.damage, isHeal: false, isCrit: result.critical });
  if (hero.currentHp <= 0) return deps.say(`${hero.name} fell!`);
  applyAttackStatus(enemy, hero, result.hitsLanded, deps.rng, deps.say);
}

/** A carried element on a strike (Rounds): a weakness, fitted under a spell's x1.5 since every shot of the battle has it, and a resistance. */
const ELEMENT_WEAK = 1.3, ELEMENT_RESIST = 0.5;
export const PASSES_THROUGH = 'It passes through!';
export const WEAK = 'Weak!';
export const RESISTED = 'Resisted.';
export const STAGGERED = 'Staggered!';

/** A hero's damage spell on an enemy; a cast from a worn item uses the rules' `itemInt`. `say` gets "Weak!" or
 *  "Resisted." when the spell's element met the target's profile (before the damage line). */
export function remixSpellOn(battle: RemixBattleRules, cmd: BattleCommand, spell: SpellData, caster: Character | undefined,
  enemy: EnemyInstance, rng: () => number, say?: (text: string) => void): number | undefined {
  if (enemy.data.ward === undefined || !caster) return undefined;
  const int = cmd.viaItem ? battle.itemInt : caster.stats.intelligence;
  const met = elementMet(spell.element, enemy);
  if (met && say) say(met === 'weak' ? WEAK : RESISTED);
  const rolled = remixSpellDamage(battle.spellPower?.[spell.id] ?? spell.power ?? 20, spell.element, int, battle.intScale,
    { ward: enemy.data.ward, weakness: enemy.data.weakness, resist: enemy.data.resist, elementalProfile: enemy.data.elementalProfile }, rng);
  return underPotency(rolled, spellPotency(caster, cmd.viaItem));   // a worn tome
}

/** Step B5 (plan 2.2): an enemy's damage spell on a hero: the spell's power times the stage's factor, under the hero's
 *  ward (magic defence times the scale); a resistance halves; no connect roll. Undefined: the classic formula. */
export function remixSpellOnHero(battle: RemixBattleRules, spell: SpellData, caster: EnemyInstance | undefined, hero: Character,
  resisted: boolean, rng: () => number): number | undefined {
  const h = battle.heroes;
  if (!h || caster?.data.spellScale === undefined) return undefined;
  return remixSpellDamage((spell.power ?? 20) * caster.data.spellScale, spell.element, 0, battle.intScale,
    { ward: partyMagicDefense(hero) * h.wardScale, resist: resisted ? spell.element : undefined }, rng);
}

/** Step B5 (plan 2.3): a hero's heal spell grows with the caster's intelligence (a cast from an item: `itemInt`), from
 *  the Remix power table, times the caster's `potency` (a worn tome; `spellPotency`). Undefined: the classic amount. */
export function remixHealOf(battle: RemixBattleRules, spell: SpellData, intelligence: number | undefined, rng: () => number, potency = 1): number | undefined {
  if (!battle.heroes || intelligence === undefined) return undefined;
  return underPotency(remixHeal(battle.heroes.healPower?.[spell.id] ?? spell.power ?? 16, intelligence, battle.intScale, rng), potency);
}

function elementMet(element: string | undefined, enemy: EnemyInstance): 'weak' | 'resist' | null {
  if (!element) return null;
  const p = enemy.data.elementalProfile;
  const weak: readonly string[] = p?.weaknesses ?? [], res: readonly string[] = [...(p?.resistances ?? []), ...(p?.immunities ?? [])];
  if (enemy.data.weakness === element || weak.includes(element)) return 'weak';
  return enemy.data.resist === element || res.includes(element) ? 'resist' : null;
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
