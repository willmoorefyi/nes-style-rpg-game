/**
 * Pass RE1 (docs/REMIX_ENGINE_PLAN.md 5): what a hero's weapon does beyond its numbers. Every field is absent on a
 * classic record, so Classic draws no extra roll: `pierce` (absorb ignored), `onHit` (a status the hit may leave),
 * `drain` (the share of the damage the wielder heals) and `slay` (a kill roll on a weak foe). Pure battle logic.
 */
import type { Character } from '../entities/Character.js';
import type { ItemData } from '../types/index.js';
import type { StatusEffect } from './StatusEffects.js';
import type { DamageEvent, EnemyInstance } from './BattleStateMachine.js';
import type { PhysicalResult } from './DamageFormula.js';
import { setEnemyHp } from './enemyHp.js';

/** The status's protection category on an enemy (`protect`), as the spells' rule has it. */
const PROTECT: Partial<Record<StatusEffect, string>> = { poison: 'poison_stone', stone: 'poison_stone', sleep: 'status', stun: 'status', blind: 'status', confuse: 'status', silence: 'status' };

/** Absorb the weapon ignores. */
export function weaponPierce(weapon: ItemData | null): number {
  return weapon?.pierce ?? 0;
}

interface TraitDeps { rng: () => number; say: (text: string) => void; damage: (event: DamageEvent) => void }

/** After a landed Fight: the kill roll, the drain and the touch status, in that order. */
export function applyWeaponTraits(deps: TraitDeps, hero: Character, heroId: string, target: EnemyInstance, result: PhysicalResult): void {
  const weapon = hero.getEquipped('weapon');
  if (!weapon || !result.hit) return;
  const protect: readonly string[] = target.data.protect ?? [];
  if (weapon.slay && target.currentHp > 0 && (target.data.baseHp ?? target.data.stats.hp) <= weapon.slay.maxHp && !protect.includes('death')
    && deps.rng() * 100 < weapon.slay.chance) {
    setEnemyHp(target, 0);
    deps.say(`${target.displayName} is slain!`);
  }
  if (weapon.drain && hero.currentHp < hero.maxHp) {
    const heal = Math.min(hero.maxHp - hero.currentHp, Math.max(1, Math.floor(result.damage * weapon.drain)));
    hero.currentHp = hero.currentHp + heal;
    deps.damage({ targetId: heroId, damage: heal, isHeal: true, isCrit: false });
  }
  const touch = weapon.onHit;
  if (touch && target.currentHp > 0 && !target.status.has(touch.status as StatusEffect) && deps.rng() * 100 < touch.chance
    && !protect.includes(PROTECT[touch.status as StatusEffect] ?? '')) {
    target.status.apply(touch.status as StatusEffect);
    deps.say(`${target.displayName} is ${touch.status === 'poison' ? 'poisoned' : touch.status}!`);
  }
}
