/**
 * Pass RE1 (docs/REMIX_ENGINE_PLAN.md 3, D-RX46): the Remix battle multipliers. Enemy records are scaled as copies
 * (HP x1.5, rounded up; a damage scale read where an enemy's attack or spell hurts a hero), never in the shared
 * cache, so a retry is not scaled twice; XP and gold are one product with the Boosts, rounded once by the battle.
 */
import type { EnemyData } from '../../types/index.js';
import type { RemixRules } from '../../types/remix.js';
import { RemixWorld } from './RemixWorld.js';

export function remixEnemy(e: EnemyData, rules: RemixRules | null): EnemyData {
  if (!rules) return e;
  const atb = RemixWorld.enemyAtb(e.id);
  const b = rules.battle;
  // step B2: HP by the enemy's stage (bosses by their own table), and the plain armour and ward
  const hp = b && atb ? (atb.boss ? b.bossHp : b.enemyHp)[atb.stage] ?? rules.enemyHp : rules.enemyHp;
  return { ...e, stats: { ...e.stats, hp: Math.ceil(e.stats.hp * hp) }, damageScale: rules.enemyDamage,
    poisonCap: rules.enemyPoisonCap, ...(atb ? { atb } : {}), ...(b ? { armour: b.plain.armour, ward: b.plain.ward } : {}) };
}

export function remixRewards<B extends { xp: number; gold: number }>(boosts: B, rules: RemixRules | null): B {
  return rules ? { ...boosts, xp: boosts.xp * rules.xp, gold: boosts.gold * rules.gold } : boosts;
}
