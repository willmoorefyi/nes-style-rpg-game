/**
 * Pass CG-3 (docs/CLASSIC_GAPS_PLAN.md 6; NES FF1, DIS bank_0C `DoPhysicalAttack`): an enemy's physical status attack
 * (`attackStatus`: a poison, paralysis, sleep, blind, stone or death touch). Each connecting hit rolls once:
 * chance c = max(1, 100 - the hero's magic defence), applied when rand[0, 200] <= c (200 never). A hero whose armour
 * or battle resistance covers the status's protection category is missed (D-CG3: the Ribbon, Aegis and ProRing).
 * The NES's bugs are not copied (D-CG17): it rolls after every swing once one connected, and takes the enemy's weakness
 * as the attack's element. Sleep, paralysis and stone cost the hero's turn through the status tick.
 */
import type { Character } from '../entities/Character.js';
import type { AttackStatus, ProtectCategory } from '../types/enemyRoster.js';
import type { EnemyInstance } from './BattleStateMachine.js';
import { partyMagicDefense } from './CombatStats.js';

/** The protection category that wards each touch (the same as the spells'). */
const PROTECT: Record<AttackStatus, ProtectCategory> = {
  poison: 'poison_stone', stone: 'poison_stone', stun: 'status', sleep: 'status', blind: 'status', death: 'death',
};

const LINE: Record<AttackStatus, string> = {
  poison: 'is poisoned!', stun: 'is paralyzed!', sleep: 'falls asleep!', blind: 'is blinded!', stone: 'is turned to stone!',
  death: 'is slain!',
};

/** The NES chance for one connecting hit, out of rand[0, 200]. */
export function touchChance(magicDefense: number): number {
  return Math.max(1, 100 - magicDefense);
}

/** One roll: rand[0, 200] (201 values) at or under the chance applies; 200 never does. */
export function touchLands(magicDefense: number, rng: () => number): boolean {
  const roll = Math.floor(rng() * 201);
  return roll !== 200 && roll <= touchChance(magicDefense);
}

/**
 * After an enemy's connecting physical attack on a living hero: roll each of its statuses once per connecting hit
 * until it lands. Returns the statuses applied.
 */
export function applyAttackStatus(enemy: EnemyInstance, hero: Character, hitsLanded: number, rng: () => number,
  say: (text: string) => void): AttackStatus[] {
  const applied: AttackStatus[] = [];
  for (const status of enemy.data.attackStatus ?? []) {
    if (hero.currentHp <= 0) break;
    if (hero.statusTracker.has(status === 'death' ? 'death' : status)) continue;
    if (hero.hasTempResist(PROTECT[status])) continue;
    const mdef = partyMagicDefense(hero);
    let landed = false;
    for (let h = 0; h < hitsLanded && !landed; h++) landed = touchLands(mdef, rng);
    if (!landed) continue;
    if (status === 'death') hero.currentHp = 0;
    else hero.statusTracker.apply(status);
    say(`${hero.name} ${LINE[status]}`);
    applied.push(status);
  }
  return applied;
}
