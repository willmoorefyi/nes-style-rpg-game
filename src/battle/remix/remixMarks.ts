/**
 * The marks a Remix battle keeps on its heroes (docs/REMIX_ABILITIES_PLAN.md 3.2, 12.12, 13): today Defend. A mark
 * that changes a roll is asked for here, where the roll is made; no action reaches into another's state.
 */
import type { RemixBattleRules } from '../../types/remix.js';

export class BattleMarks {
  private readonly defending = new Set<string>();
  constructor(private readonly rules: RemixBattleRules | undefined) {}

  /** The battle has the Defend command. */
  get canDefend(): boolean { return !!this.rules?.defend; }
  /** The share of a fill a defender's next gauge starts at. */
  get defendStart(): number { return this.rules?.defend?.gauge ?? 0; }
  defend(heroId: string): void { if (this.canDefend) this.defending.add(heroId); }
  isDefending(heroId: string): boolean { return this.defending.has(heroId); }

  /** The factor on damage a hero takes from an enemy's strike or spell, after rows and armour. */
  taken(heroId: string): number { return this.defending.has(heroId) ? this.rules?.defend?.taken ?? 1 : 1; }

  /** The hero's next turn takes the stage: Defend ends (so one Defend after another leaves no gap). A hero that waits
   *  at the menu keeps it, at the price of every action it does not take. */
  turnStarts(heroId: string): void { this.defending.delete(heroId); }
  fell(heroId: string): void { this.defending.delete(heroId); }
  clear(): void { this.defending.clear(); }

  /** The mark the party panel shows for a hero, or null. */
  tag(heroId: string): string | null { return this.defending.has(heroId) ? 'DEF' : null; }
}
