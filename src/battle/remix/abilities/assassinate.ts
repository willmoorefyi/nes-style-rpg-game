/**
 * Assassinate (docs/REMIX_ABILITIES_PLAN.md 7, 12.8). On a non-boss: an instant kill at `min(most, chance + level -
 * enemy level)` %, halved when the enemy's level is above the hero's; a failure deals nothing; an enemy that is
 * protected against death is unaffected. On a boss: one strike whose landed hits are all critical, at `power`.
 */
import type { RemixAbility } from '../../../types/remix.js';
import type { BattleCommand } from '../../BattleCommands.js';
import { setEnemyHp } from '../../enemyHp.js';
import type { EnemyInstance } from '../../types.js';
import type { ActionDeps } from '../remixActions.js';
import { executeRemixAttack, remixHits, STAGGERED } from '../remixFight.js';
import { one, type Played } from '../remixPlayed.js';
import { fillAfterStrike } from './strike.js';

/** The kill's chance (0 to 100) for a hero of `level`. */
export function killChance(ability: RemixAbility, level: number, target: EnemyInstance): number {
  const foe = target.data.level ?? level;
  const chance = Math.min(ability.most ?? 100, (ability.chance ?? 0) + level - foe);
  return Math.max(0, foe > level ? chance / 2 : chance);
}

export function assassinate(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId), target = d.enemies.find((e) => e.id === cmd.targetId);
  if (!hero || !target || target.currentHp <= 0) { d.say('No target.'); return one('lost'); }
  const next = fillAfterStrike(d, hero, ability);
  if (!target.data.remixBoss) {
    if (target.data.protect?.includes('death')) { d.say('Unaffected.'); return { ...one('lost'), next }; }
    if (d.rng() * 100 >= killChance(ability, hero.level, target)) { d.say(`${hero.name} found no opening.`); return { ...one('lost'), next }; }
    const damage = target.currentHp;
    setEnemyHp(target, 0);
    d.damage({ targetId: target.id, damage, isHeal: false, isCrit: true });
    d.say(`${hero.name} strikes true!`);
    d.say(`${target.displayName} defeated!`);
    return { kind: 'heroFight', hits: 1, next };
  }
  const ranged = hero.getEquipped('weapon')?.reach === 'ranged';
  const key = executeRemixAttack(d.hit, cmd.actorId, target.id, d.rows.heroStrike(cmd.actorId, target, ranged) * (ability.power ?? 1) * d.marks.strike(cmd.actorId, false),
    d.battle?.stagger?.pierce, { ...d.abilities.strike(cmd.actorId, target.id), crit: true });
  if (d.missed()) return { ...one('lost'), next };
  if (key && target.currentHp > 0 && d.stagger(target.id)) d.say(STAGGERED);
  return { kind: 'heroFight', hits: remixHits(hero, target), next };
}
