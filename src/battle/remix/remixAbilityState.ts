/**
 * What a Remix battle remembers of its abilities (docs/REMIX_ABILITIES_PLAN.md 6.2): cooldowns by hero and ability,
 * counted in the hero's own turns; Break's stacks on an enemy; Shout's aim on a hero. A roll asks here for what
 * changes it (`strike`); no ability reaches into another's state. Cleared at the battle's end.
 */
import type { RemixAbility } from '../../types/remix.js';

/** What the marks change on one hero's strike at one enemy: a factor on its armour, hit % added, a factor on the damage. */
export interface StrikeMods {
  armour: number; hit: number; damage?: number;
  /** Abilities step A5: the strike cannot miss (Aim); every hit that lands is critical (Assassinate on a boss). */
  sure?: boolean; crit?: boolean;
  /** Abilities step A5b: an element the strike carries (Rounds). */
  element?: string;
}

export class AbilityState {
  private readonly cooling = new Map<string, number>();        // `${heroId}:${abilityId}` -> own turns left
  private readonly broken = new Map<string, { stacks: number; share: number }>();   // enemy id
  private readonly aim = new Map<string, { hit: number; power: number; turns: number }>();   // hero id
  private readonly rounds = new Map<string, string>();   // hero id -> the element its shots carry
  private readonly stolen = new Set<string>();   // enemy id: one success an enemy a battle
  constructor(private readonly records: readonly RemixAbility[], private readonly verbs: Readonly<Record<string, string>> = {}) {}

  /** The menu row of a class with two or more abilities. */
  verb(classId: string): string { return this.verbs[classId] ?? 'Skill'; }

  get any(): boolean { return this.records.length > 0; }
  byId(id: string | undefined): RemixAbility | undefined { return this.records.find((a) => a.id === id); }
  /** A class's abilities, in the file's order. */
  of(classId: string): RemixAbility[] { return this.records.filter((a) => a.classes.includes(classId)); }

  /** Own turns before `heroId` may use the ability again (0: ready). */
  turnsLeft(heroId: string, abilityId: string): number { return this.cooling.get(`${heroId}:${abilityId}`) ?? 0; }
  /** The ability was used: its cooldown starts (this turn's own count-down has already run, so it is not counted). */
  used(heroId: string, ability: RemixAbility): void { if (ability.cooldown > 0) this.cooling.set(`${heroId}:${ability.id}`, ability.cooldown); }

  /** A hero's turn takes the stage: its cooldowns and its Shout turns count one down. */
  turnStarts(heroId: string): void {
    for (const [key, left] of this.cooling) if (key.startsWith(`${heroId}:`)) left <= 1 ? this.cooling.delete(key) : this.cooling.set(key, left - 1);
    const aim = this.aim.get(heroId);
    if (aim) aim.turns <= 0 ? this.aim.delete(heroId) : (aim.turns -= 1);
  }

  /** Break: one more stack on the enemy (most `ability.stacks`); the stacks it now has. */
  breakArmour(enemyId: string, ability: RemixAbility): number {
    const stacks = Math.min(ability.stacks ?? 1, (this.broken.get(enemyId)?.stacks ?? 0) + 1);
    this.broken.set(enemyId, { stacks, share: ability.armour ?? 0 });
    return stacks;
  }
  breakStacks(enemyId: string): number { return this.broken.get(enemyId)?.stacks ?? 0; }
  /** Shout: the hero's hit % and its strikes' damage are raised for `turns` of its own turns (a second Shout renews, it
   *  does not add). */
  raiseAim(heroId: string, hit: number, power: number, turns: number): void { this.aim.set(heroId, { hit, power, turns }); }
  aimOf(heroId: string): number { return this.aim.get(heroId)?.hit ?? 0; }

  /** The factor on the enemy's armour and the hit % added, for `heroId`'s strike at `enemyId`. */
  strike(heroId: string, enemyId: string): StrikeMods {
    const b = this.broken.get(enemyId);
    return { armour: b ? Math.max(0, 1 - b.stacks * b.share) : 1, hit: this.aimOf(heroId), damage: this.aim.get(heroId)?.power ?? 1 };
  }

  /** Rounds: the element the hero's shots carry for the battle (a new pick replaces it). */
  loadRounds(heroId: string, element: string): void { this.rounds.set(heroId, element); }
  roundOf(heroId: string): string | undefined { return this.rounds.get(heroId); }

  /** Steal took the enemy's item. */
  robbed(enemyId: string): void { this.stolen.add(enemyId); }
  wasRobbed(enemyId: string): boolean { return this.stolen.has(enemyId); }

  /** A combatant fell (a hero's aim ends; an enemy's stacks go with it) or left by a form change. */
  drop(id: string): void { this.aim.delete(id); this.broken.delete(id); this.rounds.delete(id); }
  clear(): void { this.cooling.clear(); this.broken.clear(); this.aim.clear(); this.stolen.clear(); this.rounds.clear(); }
}
