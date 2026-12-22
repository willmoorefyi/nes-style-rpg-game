/**
 * Step B2 (docs/REMIX_BATTLE_PLAN.md 2): what a hero does to an enemy in a Remix battle. Armour and ward are
 * percentages (armour 100 halves a hit), a weapon passes a share of the armour, and a spell grows with its caster's
 * intelligence and rolls no connect. Pure; every roll goes through the injected `rng`.
 */
import { randInt, type PhysicalAttacker, type PhysicalResult } from '../DamageFormula.js';
import { magicElementMultiplier, type ElementalProfile, type ElementType } from '../Elements.js';

const HIT_BASE = 168;
const HELPLESS_BONUS = 40;
const BLIND_PENALTY = 40;

export interface RemixDefender {
  evade: number;
  /** The enemy's armour with its defence buff. */
  armour: number;
  helpless?: boolean;
  blind?: boolean;
  /** Step B5: the least chance (0 to 1) the strike lands with (an enemy on a hero). */
  landFloor?: number;
}

/** The armour a strike meets: the share the weapon passes comes off first, then its flat pierce. */
export function armourMet(armour: number, piercePct = 0, pierce = 0): number {
  return Math.max(0, armour * (1 - piercePct) - pierce);
}

/** What `armour` leaves of a hit: 100 / (100 + armour). */
export function armourFactor(armour: number): number {
  return 100 / (100 + Math.max(0, armour));
}

/**
 * A hero's Fight. Per hit: the classic land roll, then `rand(A, 2A)` under the armour (at least 1); a critical adds a
 * second `rand(A, 2A)` under the same armour. It draws the random numbers the classic attack draws, in its order.
 */
export function remixPhysical(attacker: PhysicalAttacker, defender: RemixDefender, rng: () => number): PhysicalResult {
  const rolled = HIT_BASE + attacker.hitPercent - defender.evade + (defender.helpless ? HELPLESS_BONUS : 0)
    - (attacker.blind ? BLIND_PENALTY : 0) + (defender.blind ? BLIND_PENALTY : 0);
  const chance = Math.max(rolled, 200 * (defender.landFloor ?? 0));
  const a = Math.max(0, attacker.attack);
  const factor = armourFactor(defender.armour);
  let damage = 0, hitsLanded = 0, critical = false;
  for (let i = 0; i < Math.max(1, attacker.hits); i++) {
    if (rng() * 200 >= chance) continue;
    hitsLanded++;
    let raw = randInt(rng, a, 2 * a);
    if (rng() * 200 < attacker.crit) {
      raw += randInt(rng, a, 2 * a);
      critical = true;
    }
    damage += Math.max(1, Math.floor(raw * factor));
  }
  return { damage, hitsLanded, critical, hit: hitsLanded > 0 };
}

/** Step B5: a hero's heal: `rand(E, 2E) x (1 + INT / intScale)`, floored. */
export function remixHeal(power: number, intelligence: number, intScale: number, rng: () => number): number {
  const e = Math.max(0, power);
  return Math.floor(randInt(rng, e, 2 * e) * (1 + intelligence / intScale));
}

export interface RemixSpellTarget {
  ward: number;
  weakness?: string;
  resist?: string;
  elementalProfile?: ElementalProfile;
}

/**
 * A hero's damage spell on an enemy: `rand(E, 2E) x (1 + INT / intScale) x element x 100 / (100 + ward)`, at least 1
 * unless the target is immune. A weakness is x1.5 and a resistance x0.5 (the classic profile).
 */
export function remixSpellDamage(power: number, element: string | undefined, intelligence: number, intScale: number,
  target: RemixSpellTarget, rng: () => number): number {
  const mult = magicElementMultiplier((element ?? 'none') as ElementType, target.elementalProfile ?? {
    weakness: target.weakness as ElementType | undefined, resist: target.resist as ElementType | undefined,
  });
  const e = Math.max(0, power);
  const raw = randInt(rng, e, 2 * e) * (1 + intelligence / intScale) * mult.effectivity * mult.damage * armourFactor(target.ward);
  return mult.damage > 0 ? Math.max(1, Math.floor(raw)) : 0;
}
