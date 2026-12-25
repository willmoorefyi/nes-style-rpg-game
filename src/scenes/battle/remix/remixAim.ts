/**
 * The target cursor of the hero choosing in a Remix battle: the active hero's arrow hides while it is up (as in
 * Classic), and on a two-sided field the hero faces what the cursor is on (remixField.ts `look`).
 */
import type { ActiveHeroMarker } from '../ActiveHeroMarker.js';
import type { BattleFieldTargeting } from '../BattleFieldTargeting.js';

export interface AimHost {
  targeting: BattleFieldTargeting;
  activeHero: ActiveHeroMarker;
  /** The target cursor of the hero choosing is on `targetId` (null: taken down); `last`: the cursor is gone. A
   *  Surrounded fight turns the hero to the enemy under it (remixField.ts `look`). */
  look?(heroId: string, targetId: string | null, last?: boolean): void;
}

export class HeroAim {
  /** The hero whose cursor is up, or null. */
  private hero: string | null = null;

  constructor(private readonly host: AimHost) {}

  /** Put the cursor up for `hero`; false when there is nothing to aim at. */
  start(hero: string | null, isParty: boolean, revive: boolean, onConfirm: (targetId: string) => void, onCancel: () => void, initialId?: string): boolean {
    const done = (f: () => void, chosen: string | null): void => {
      this.hero = null;
      this.host.activeHero.setArrowVisible(true);
      if (hero) this.host.look?.(hero, chosen, true);   // chosen: it keeps facing its target; cancelled: it turns back
      f();
    };
    this.host.activeHero.setArrowVisible(false);
    if (!this.host.targeting.enterFieldTargeting(isParty, revive, (id) => done(() => onConfirm(id), id), () => done(onCancel, null), initialId)) return false;
    this.hero = hero;
    this.look();
    return true;
  }

  /** One frame of the cursor. */
  update(): void {
    this.host.targeting.updateFieldTargeting();
    this.host.targeting.updateTargetVisuals();
    this.look();
  }

  /** Take the cursor down under the hero (its menu closes): the hero stays as it stood. */
  drop(): void {
    if (this.hero) this.host.look?.(this.hero, null, true);
    this.hero = null;
    this.host.targeting.clearTargetArrow();
  }

  private look(): void {
    const id = this.host.targeting.targetId;
    if (this.hero && id) this.host.look?.(this.hero, id);
  }
}
