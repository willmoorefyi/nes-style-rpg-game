/**
 * Step B4 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 4, docs/REMIX_MODE_PLAN.md 4.10): rows and reach. A hero stands in the
 * front or the rear; a rear hero is targeted half as often, deals half of a melee strike and takes 0.7 of one. An enemy
 * called to the rear is covered the same way while an enemy of the front still stands. Ranged strikes and spells
 * ignore rows both ways. The battle's formation (Back Attack, Surrounded, Flank) changes how the rows count.
 */
import type { Character } from '../../entities/Character.js';
import type { RemixRowRules, Row } from '../../types/remix.js';
import type { BattleConfig } from '../BattleStateMachine.js';
import { openingLine, type Opening } from '../openingRound.js';
import type { EnemyInstance } from '../types.js';

/** How the battle was joined: Back Attack swaps the heroes' rows, Surrounded has none, Flank hurts the enemies more. */
export type Formation = 'back' | 'surrounded' | 'flank';
export type RemixBattleConfig = BattleConfig & {
  formation?: Formation;
  /** Plan E13 of docs/REMIX_ATTACK_PLAN.md: whether party member `index`'s Fight plays a `place: dual` move now (the
   *  view knows the move its weapon resolves to). Absent (a headless battle): a second weapon always strikes. */
  dualFight?: (index: number) => boolean;
};

/** The row a hero stands in when the player has not chosen: the rules' rear lines (by class id), else the front. */
export function defaultRow(c: Character, rules: RemixRowRules | undefined): Row {
  return c.row ?? (rules?.rearClasses.includes(c.classData.id) ? 'rear' : 'front');
}

/** The gauges' opening and the line a formation gives: a Back Attack and Surrounded start as an ambush, a Flank as a
 *  first strike; no formation: the battle's own opening. */
export function formationOpening(config: RemixBattleConfig): { opening: Opening; line: string | null } {
  const f = config.formation;
  if (!f) return { opening: config.opening ?? 'normal', line: openingLine(config.opening ?? 'normal') };
  return f === 'flank' ? { opening: 'first', line: 'The enemy is flanked!' }
    : { opening: 'surprised', line: f === 'back' ? 'Back attack!' : 'Surrounded!' };
}

/** Step B4 (docs/REMIX_MODE_PLAN.md 4.10): the classic roll's ambush is a Back Attack two times in three and Surrounded
 *  once; its first strike is a Flank one time in three. One draw, only when the roll was not normal. */
export function formationFor(opening: Opening, rng: () => number): Formation | undefined {
  if (opening === 'normal') return undefined;
  const third = rng() < 1 / 3;
  return opening === 'surprised' ? (third ? 'surrounded' : 'back') : third ? 'flank' : undefined;
}

const other = (r: Row): Row => (r === 'front' ? 'rear' : 'front');

export class BattleRows {
  private readonly heroes = new Map<string, Row>();

  constructor(private readonly rules: RemixRowRules | undefined, private readonly party: ReadonlyMap<string, Character>,
    private readonly enemies: readonly EnemyInstance[], readonly formation: Formation | undefined) {
    for (const [id, c] of party) this.heroes.set(id, defaultRow(c, rules));
  }

  /** Whether rows count at all (the rules are loaded). */
  get on(): boolean { return !!this.rules; }

  /** The row the hero chose (the Row command changes it; a Back Attack does not). */
  chosen(id: string): Row { return this.heroes.get(id) ?? 'front'; }
  /** The row the hero fights from: Surrounded has no rear, a Back Attack swaps the rows. */
  hero(id: string): Row {
    if (!this.rules || this.formation === 'surrounded') return 'front';
    return this.formation === 'back' ? other(this.chosen(id)) : this.chosen(id);
  }
  /** The Row command: the hero steps to the other row and keeps it after the battle; returns the row it now fights from. */
  move(id: string): Row {
    const row = other(this.chosen(id));
    this.heroes.set(id, row);
    const hero = this.party.get(id);
    if (hero) hero.row = row;
    return this.hero(id);
  }

  /** An enemy's row: the rear only while an enemy of the front stands. */
  enemy(e: EnemyInstance): Row {
    if (!this.rules || e.data.row !== 'rear') return 'front';
    return this.enemies.some((x) => x.currentHp > 0 && x.data.row !== 'rear') ? 'rear' : 'front';
  }

  /** The targeting weights of the heroes, in party order (front 2, rear 1). */
  weights(ids: readonly string[]): number[] {
    const r = this.rules;
    return ids.map((id) => (!r ? 1 : this.hero(id) === 'rear' ? r.rearWeight : r.frontWeight));
  }

  /** The factor on a hero's strike: a melee strike from the rear, on the rear, or both (never under the floor). */
  heroStrike(heroId: string, target: EnemyInstance, ranged: boolean): number {
    const r = this.rules;
    if (!r) return 1;
    const flank = this.formation === 'flank' ? r.flank : 1;
    if (ranged) return flank;
    const rows = (this.hero(heroId) === 'rear' ? r.rear : 1) * (this.enemy(target) === 'rear' ? r.rear : 1);
    return Math.max(r.floor, rows) * flank;
  }

  /** The factor on an enemy's strike on a hero (a ranged enemy ignores rows). */
  enemyStrike(enemy: EnemyInstance, heroId: string): number {
    const r = this.rules;
    if (!r || enemy.data.attack === 'ranged') return 1;
    return Math.max(r.floor, (this.enemy(enemy) === 'rear' ? r.rear : 1) * (this.hero(heroId) === 'rear' ? r.rearTaken ?? r.rear : 1));
  }
}
