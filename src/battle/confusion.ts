/**
 * Pass CG-9 (docs/CLASSIC_GAPS_PLAN.md 10; NES FF1, DIS bank_0C, facts §3): CONF's confusion. A confused enemy recovers
 * with 25 % when its turn comes up ("came to its senses"); otherwise it casts FIRE on a random monster of its own side,
 * itself included. Sleep and paralysis come first (the status tick skips such a turn). Heroes are never confused on
 * the NES (no enemy inflicts it). The NES hang when the last enemy fells itself is not copied (D-CG13): the battle's
 * end check runs after every action as usual.
 */
import type { BattleCommand } from './BattleCommands.js';
import type { DamageEvent, EnemyInstance } from './BattleStateMachine.js';
import type { SpellData } from '../types/index.js';
import { magicDamage } from './DamageFormula.js';
import { setEnemyHp } from './enemyHp.js';

/** The recovery chance on each of a confused enemy's turns (DIS: `random < $40`). */
export const CONFUSE_RECOVERY = 0.25;

export type ConfusedTurn = { recovered: true } | { recovered: false; targetId: string };

/** Roll a confused enemy's turn: recover, or pick a FIRE target among its own living side (itself included). */
export function confusedTurn(enemy: EnemyInstance, side: readonly EnemyInstance[], rng: () => number): ConfusedTurn {
  if (rng() < CONFUSE_RECOVERY) {
    enemy.status.remove('confuse');
    return { recovered: true };
  }
  const living = side.filter((e) => e.currentHp > 0);
  const pick = living[Math.min(living.length - 1, Math.floor(rng() * living.length))] ?? enemy;
  return { recovered: false, targetId: pick.id };
}

/** The command a confused enemy queues this round (a recovered one loses the turn, as on the NES). */
export function confusedCommand(enemy: EnemyInstance, side: readonly EnemyInstance[], rng: () => number,
  say: (text: string) => void): BattleCommand {
  const t = confusedTurn(enemy, side, rng);
  if (t.recovered) {
    say(`${enemy.displayName} came to its senses!`);
    return { type: 'fight', actorId: enemy.id, skip: true };
  }
  return { type: 'magic', actorId: enemy.id, spellId: 'fire', targetId: t.targetId, confused: true };
}

export interface ConfusedFireDeps {
  enemies: readonly EnemyInstance[];
  spell: SpellData | undefined;
  rng: () => number;
  say: (text: string) => void;
  damage: (e: DamageEvent) => void;
}

/** A confused enemy's FIRE on one of its own side, at its turn. */
export function castConfusedFire(deps: ConfusedFireDeps, cmd: BattleCommand): void {
  const caster = deps.enemies.find((e) => e.id === cmd.actorId);
  const target = deps.enemies.find((e) => e.id === cmd.targetId && e.currentHp > 0);
  if (!caster || caster.currentHp <= 0 || !target || !deps.spell) return;
  deps.say(`${caster.displayName} casts FIRE!`);
  const { damage } = magicDamage({ power: deps.spell.power ?? 10, accuracy: deps.spell.accuracy, element: deps.spell.element },
    { magicDefense: target.data.stats.magicDefense, weakness: target.data.weakness, resist: target.data.resist,
      elementalProfile: target.data.elementalProfile }, deps.rng);
  setEnemyHp(target, Math.max(0, target.currentHp - damage));
  deps.say(`${target.displayName} takes ${damage} damage!`);
  deps.damage({ targetId: target.id, damage, isHeal: false, isCrit: false, spellElement: deps.spell.element });
  if (target.currentHp <= 0) deps.say(`${target.displayName} defeated!`);
}
