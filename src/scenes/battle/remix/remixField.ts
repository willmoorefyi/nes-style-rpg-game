/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16): how a formation is drawn.
 * - **Back Attack**: the field is mirrored. Every actor stands in the actors layer's mirrored group (fieldMirror.ts):
 *   the party on the left, the enemies on the right, each facing the other; the rows are the swapped ones
 *   (remixRowView.ts reads `BattleRows.hero`), so a rear-set hero stands nearest the enemies.
 * - **Surrounded**: the party stands in one line in the middle of the screen and the enemies on both sides
 *   (rendering/EnemyLayoutSides.ts); the right side's enemies stand in the mirrored group. A hero faces a side: it
 *   stands in the plain layer (facing left) or in a mirrored wrapper of its own (facing right), at the same place
 *   on screen and in the draw order (`turnInPlace`: the line's heroes overlap, an upper one under the one below it).
 *   The facing rule: at the start the heroes face the two sides in turn (slot 0 left, slot 1 right, ...); a hero turns
 *   to the enemy it acts on, and to an enemy that strikes it alone; a hero whose side has no enemy left turns to the
 *   other side when the next action takes the stage. To run, all turn left (the run goes off the right edge).
 *   While the player's target cursor is on an enemy, the hero choosing faces that enemy's side (`look`; the user's
 *   answer of 2026-12-24: the cursor turn only, a turn stays a snap); a cancelled cursor turns it back. A turn keeps
 *   the hero's place on screen: what it stands off its place in line (the active hero's step) is mirrored with it.
 * A battle with no formation, and a Flank, make no group and move nothing.
 */
import type { Container } from 'pixi.js';
import { isEnemyId, isPartyId } from '../../../battle/battleIds.js';
import type { Formation } from '../../../battle/remix/remixRows.js';
import type { BattleView } from '../../../battle/types.js';
import { SIDE_PARTY_X, computeSurroundedLayout, surroundedFits, type LayoutSide } from '../../../rendering/EnemyLayoutSides.js';
import type { BattleDisplayManager } from '../BattleDisplayManager.js';
import type { BattleLayers } from '../BattleLayers.js';
import { layerFor, setMirrored, turnInPlace } from '../fieldMirror.js';
import { partySlot } from '../partySprites.js';
import type { TargetSides } from '../targetSides.js';

/** The width of a hero's cell on screen (80 px of art at 2x): the line's x is the cell's middle. */
const HERO_CELL = 160;
const indexOf = (id: string): number => Number(id.split('_')[1]);
const other = (s: LayoutSide): LayoutSide => (s === 'left' ? 'right' : 'left');

export class RemixFieldView {
  /** Surrounded: the side of each enemy (the layout's split) and the side each hero faces. */
  private sides: LayoutSide[] = [];
  private facing: LayoutSide[] = [];
  /** Surrounded: each hero's x in line (the same on screen whichever side it faces). */
  private home: number[] = [];
  /** The hero the target cursor turned, and the side it faced before. */
  private looked: { hero: number; side: LayoutSide } | null = null;

  constructor(private readonly formation: Formation | undefined, private readonly layers: BattleLayers,
    private readonly display: BattleDisplayManager, private readonly battle: Pick<BattleView, 'allEnemies' | 'allParty'>) {
    if (formation === 'surrounded') display.enemyLayout = { fits: surroundedFits, boxes: (inputs) => {
      const laid = computeSurroundedLayout(inputs);
      this.sides = laid.sides;
      return laid.boxes;
    } };
  }

  /** The cursor's sides on a two-sided field (null: one side). */
  get targetSides(): TargetSides | null {
    return this.formation === 'surrounded' ? (i) => this.sideOf(i) : null;
  }
  /** The side enemy `i` stands on, as the screen shows it. */
  sideOf(i: number): LayoutSide {
    return this.formation === 'back' ? 'right' : this.sides[i] ?? 'left';
  }
  /** The side hero `i` faces, as the screen shows it. */
  facingOf(i: number): LayoutSide {
    return this.formation === 'back' ? 'right' : this.facing[i] ?? 'left';
  }

  /** The sprites are made: put each where the formation has it. */
  arrange(): void {
    const { display, formation } = this;
    if (formation !== 'back' && formation !== 'surrounded') return;
    display.enemySprites.forEach((s, i) => this.place(s, this.sideOf(i)));
    if (formation === 'surrounded') {
      const sides = new Set(this.sides);
      this.facing = display.partySprites.map((_, i) => (sides.size < 2 ? this.sides[0] ?? 'left' : i % 2 === 0 ? 'left' : 'right'));
      display.partySprites.forEach((s, i) => { s.x += this.lineDx(i); this.home[i] = s.x; });
    }
    display.partySprites.forEach((s, i) => this.turn(s, this.facingOf(i)));
  }

  /** Late art replaced a sprite: the new one stands where the formation has it (it took the old one's layer). */
  swapped(next: Container): void {
    const { display, formation } = this;
    if (formation !== 'back' && formation !== 'surrounded') return;
    const hero = display.partySprites.indexOf(next), enemy = display.enemySprites.indexOf(next);
    if (enemy >= 0) this.place(next, this.sideOf(enemy));
    if (hero >= 0 && formation === 'surrounded') { next.x += this.lineDx(hero); this.home[hero] = next.x; }
  }

  /** An action takes the stage (nothing is in motion): the heroes turn as the facing rule has it. */
  aim(info: { actorId: string; targetId?: string }): void {
    if (this.formation !== 'surrounded') return;
    this.settle();
    const { actorId, targetId } = info;
    if (!targetId) return;
    if (isPartyId(actorId) && isEnemyId(targetId)) this.face(indexOf(actorId), this.sideOf(indexOf(targetId)));
    else if (isEnemyId(actorId) && isPartyId(targetId)) this.face(indexOf(targetId), this.sideOf(indexOf(actorId)));
  }

  /**
   * The target cursor of the hero choosing (`heroId`) is on `targetId`: on an enemy the hero faces its side; on anything
   * else (an ally, or null: the cursor was taken down) it faces the side it faced before the cursor. `last`: the cursor
   * is gone (chosen or cancelled), so the facing it leaves is the hero's own.
   */
  look(heroId: string, targetId: string | null, last = false): void {
    if (this.formation !== 'surrounded') return;
    const hero = indexOf(heroId);
    if (this.looked?.hero !== hero) this.looked = { hero, side: this.facingOf(hero) };
    this.face(hero, targetId && isEnemyId(targetId) ? this.sideOf(indexOf(targetId)) : this.looked.side);
    if (last) this.looked = null;
  }

  /** The party runs: every hero faces left, so the run goes off the right edge as in any battle. */
  gather(): void {
    if (this.formation === 'surrounded') this.facing.forEach((_, i) => this.face(i, 'left'));
  }

  /** The layer the run's dust is drawn on (the heroes' own space). */
  runLayer(): Container {
    return layerFor(this.display.partySprites[0], this.layers.fx.spell);
  }

  /** A hero whose side has no enemy standing turns to the other side. */
  private settle(): void {
    const alive = (side: LayoutSide): boolean => this.battle.allEnemies.some((e, i) => e.currentHp > 0 && this.sideOf(i) === side);
    this.facing.forEach((side, i) => { if (!alive(side) && alive(other(side))) this.face(i, other(side)); });
  }

  private face(i: number, side: LayoutSide): void {
    const sprite = this.display.partySprites[i];
    if (!sprite || this.facing[i] === side) return;
    this.facing[i] = side;
    this.turn(sprite, side);
    const home = this.home[i];
    if (home !== undefined) sprite.x = 2 * home - sprite.x;   // off its place in line (the active step): the same place on screen
  }

  /** A hero faces `side`: a Back Attack's stands in the group with every actor; a Surrounded one turns in place. */
  private turn(sprite: Container, side: LayoutSide): void {
    if (this.formation === 'surrounded') turnInPlace(sprite, this.layers.actors, side === 'right');
    else this.place(sprite, side);
  }

  private place(sprite: Container, side: LayoutSide): void {
    setMirrored(sprite, this.layers.actors, side === 'right');
  }

  /** Surrounded: from hero i's slot to the line in the middle (the cell's middle on the line, so a turn keeps the place). */
  private lineDx(i: number): number {
    return SIDE_PARTY_X - HERO_CELL / 2 - partySlot(i, this.display.partySprites.length).x;
  }
}
