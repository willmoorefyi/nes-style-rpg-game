/**
 * The marks a Remix battle keeps on its heroes (docs/REMIX_ABILITIES_PLAN.md 3.2, 6.3, 12.12, 13, 17): Defend,
 * Sentinel, Rage and Focus. A mark that changes a roll is asked for here, where the roll is made; no action reaches
 * into another's state.
 */
import type { RemixBattleRules } from '../../types/remix.js';

interface Focus { stacks: number; per: number; taken: number }

export class BattleMarks {
  private readonly defending = new Set<string>();
  private readonly sentinels = new Map<string, number>();                       // hero id -> the factor on what it takes
  private readonly raging = new Map<string, { attack: number; taken: number }>();
  private readonly focused = new Map<string, Focus>();
  private readonly steadied = new Map<string, number>();                        // hero id -> the factor on its next shot
  constructor(private readonly rules: RemixBattleRules | undefined) {}

  /** The battle has the Defend command. */
  get canDefend(): boolean { return !!this.rules?.defend; }
  /** The share of a fill a defender's next gauge starts at. */
  get defendStart(): number { return this.rules?.defend?.gauge ?? 0; }
  defend(heroId: string): void { if (this.canDefend) this.defending.add(heroId); }
  isDefending(heroId: string): boolean { return this.defending.has(heroId); }

  /** Sentinel: until the hero's next turn, single-target strikes on its allies go to it, at `taken` of their damage. */
  sentinel(heroId: string, taken: number): void { this.sentinels.set(heroId, taken); }
  isSentinel(heroId: string): boolean { return this.sentinels.has(heroId); }
  /** Rage, for the battle or until the hero falls: its strikes at `attack`, what it takes at `taken`, no menu. */
  rage(heroId: string, attack: number, taken: number): void { this.raging.set(heroId, { attack, taken }); }
  isRaging(heroId: string): boolean { return this.raging.has(heroId); }
  /** Focus: one more stack (most `most`); the stacks now banked. While banked the hero takes `taken`. */
  focus(heroId: string, most: number, per: number, taken: number): number {
    const stacks = Math.min(most, (this.focused.get(heroId)?.stacks ?? 0) + 1);
    this.focused.set(heroId, { stacks, per, taken });
    return stacks;
  }
  focusStacks(heroId: string): number { return this.focused.get(heroId)?.stacks ?? 0; }
  /** The bank is spent (a Fight, Burst) or lost (a hit): the stacks it held. */
  spendFocus(heroId: string): number {
    const stacks = this.focusStacks(heroId);
    this.focused.delete(heroId);
    return stacks;
  }

  /** Steady: the hero's next shot ignores armour and deals `power`. `takeSteady` spends it (1: none was up). */
  steady(heroId: string, power: number): void { this.steadied.set(heroId, power); }
  isSteady(heroId: string): boolean { return this.steadied.has(heroId); }
  takeSteady(heroId: string): number {
    const power = this.steadied.get(heroId) ?? 1;
    this.steadied.delete(heroId);
    return power;
  }

  /** The factor on the hero's strike: Rage's, and for a Fight (`fight`) the banked Focus, which the call spends. */
  strike(heroId: string, fight = true): number {
    const per = fight ? this.focused.get(heroId)?.per ?? 0 : 0, stacks = fight ? this.spendFocus(heroId) : 0;
    return (this.raging.get(heroId)?.attack ?? 1) * (1 + per * stacks);
  }

  /** The factor on damage a hero takes from an enemy's strike or spell, after rows and armour: Defend, Sentinel, Rage,
   *  Focus, in that order (a product). */
  taken(heroId: string): number {
    return (this.defending.has(heroId) ? this.rules?.defend?.taken ?? 1 : 1) * (this.sentinels.get(heroId) ?? 1)
      * (this.raging.get(heroId)?.taken ?? 1) * (this.focused.get(heroId)?.taken ?? 1);
  }
  /** An enemy's strike, slam or spell took HP from the hero: a banked Focus loses a stack (a hero's own poison does not count). */
  hurt(heroId: string): void {
    const f = this.focused.get(heroId);
    if (f && f.stacks > 1) f.stacks--; else this.focused.delete(heroId);
  }

  /** The hero's next turn takes the stage: Defend and Sentinel end (so one Defend after another leaves no gap). A hero
   *  that waits at the menu keeps them, at the price of every action it does not take. */
  turnStarts(heroId: string): void { this.defending.delete(heroId); this.sentinels.delete(heroId); }
  fell(heroId: string): void { for (const m of [this.defending, this.sentinels, this.raging, this.focused, this.steadied]) m.delete(heroId); }
  clear(): void { for (const m of [this.defending, this.sentinels, this.raging, this.focused, this.steadied]) m.clear(); }

  /** The mark the party panel shows for a hero, or null: RAGE, SENT, STDY, FOC1 to FOC3, DEF, in that order. */
  tag(heroId: string): string | null {
    if (this.raging.has(heroId)) return 'RAGE';
    if (this.sentinels.has(heroId)) return 'SENT';
    if (this.steadied.has(heroId)) return 'STDY';
    const f = this.focusStacks(heroId);
    return f > 0 ? `FOC${f}` : this.defending.has(heroId) ? 'DEF' : null;
  }
}
