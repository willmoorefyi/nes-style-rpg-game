/**
 * Steal (docs/REMIX_ABILITIES_PLAN.md 7): a strike, then a steal roll at `base + level - enemy level` % (the ninja's
 * record adds `bonus`), clamped. One success an enemy a battle; the item goes to the battle's inventory at once.
 * A boss gives nothing unless the steal table names it.
 */
import { ItemRegistry } from '../../../data/ItemRegistry.js';
import type { RemixAbility, StealRules } from '../../../types/remix.js';
import type { BattleCommand } from '../../BattleCommands.js';
import type { EnemyInstance } from '../../types.js';
import type { ActionDeps } from '../remixActions.js';
import { executeRemixAttack, remixHits, STAGGERED } from '../remixFight.js';
import { one, type Played } from '../remixPlayed.js';
import { fillAfterStrike } from './strike.js';

/** The chance (0 to 100) that a hero of `level` steals from `target`. */
export function stealChance(rules: StealRules, level: number, target: EnemyInstance, bonus = 0): number {
  return Math.min(rules.max, Math.max(rules.min, rules.base + bonus + level - (target.data.level ?? level)));
}

const byStage = (rows: Array<[number, string]> | undefined, stage: number): string | undefined =>
  [...(rows ?? [])].reverse().find(([from]) => stage >= from)?.[1];

/** What a success takes: the rare item (by family, else by stage) `rare` of the time, else the common one. */
export function stealLoot(rules: StealRules, target: EnemyInstance, rng: () => number): string | undefined {
  const stage = target.data.remixStage ?? 1, common = byStage(rules.common, stage);
  if (rng() >= rules.rare) return common;
  return rules.rareFamily?.[target.data.family ?? ''] ?? byStage(rules.rareStage, stage) ?? common;
}

/** The enemy has something to take: not robbed yet, and not a boss the table leaves out. */
export function canRob(d: Pick<ActionDeps, 'abilities' | 'battle'>, target: EnemyInstance): boolean {
  const rules = d.battle?.steal;
  return !!rules && !d.abilities.wasRobbed(target.id) && (!target.data.remixBoss || !!rules.bosses?.includes(target.data.id));
}

export function steal(d: ActionDeps, cmd: BattleCommand, ability: RemixAbility): Played {
  const hero = d.partyById.get(cmd.actorId), target = d.enemies.find((e) => e.id === cmd.targetId), rules = d.battle?.steal;
  if (!hero || !target || target.currentHp <= 0) { d.say('No target.'); return one('lost'); }
  const ranged = hero.getEquipped('weapon')?.reach === 'ranged';
  const key = executeRemixAttack(d.hit, cmd.actorId, target.id, d.rows.heroStrike(cmd.actorId, target, ranged) * (ability.power ?? 1) * d.marks.strike(cmd.actorId, false),
    d.battle?.stagger?.pierce, d.abilities.strike(cmd.actorId, target.id));
  const next = fillAfterStrike(d, hero, ability), landed = !d.missed();
  if (!rules || !canRob(d, target)) d.say('Nothing to steal.');
  else if (d.rng() * 100 >= stealChance(rules, hero.level, target, ability.bonus)) d.say(`${hero.name} could not steal.`);
  else {
    const item = stealLoot(rules, target, d.rng);
    d.abilities.robbed(target.id);
    if (item && d.inventory?.canAdd(item)) { d.inventory.add(item); d.say(`Stole ${ItemRegistry.getItem(item)?.name ?? item}!`); }
    else d.say('Nothing to steal.');
  }
  if (!landed) return { ...one('lost'), next };
  if (key && target.currentHp > 0 && d.stagger(target.id)) d.say(STAGGERED);
  return { kind: 'heroFight', hits: remixHits(hero, target), next };
}
