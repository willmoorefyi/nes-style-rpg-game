/**
 * The Remix Order screen's picture of the formation (docs/REMIX_BATTLE_SYSTEM_PLAN.md 13): each hero's battle sprite
 * at half size, in the party's order from the top, in the front column or the rear one. As in battle the enemies are
 * to the left, so the rear column is the right one. Classic has no rows and never builds this.
 */
import { BitmapText, Container, Graphics, Sprite } from 'pixi.js';
import type { Character } from '../../entities/Character.js';
import { characterAtlas } from '../../rendering/CharacterAtlas.js';
import { Window } from '../../ui/Window.js';
import { nesStyle } from '../../ui/NESFont.js';

/** The picture's sprites are the battle's at this factor. */
const PICTURE_SCALE = 0.5;
/** A hero's box in the picture (the battle's 80 x 80 body at 2x, halved). */
export const HERO_BOX = 80;
const SLOT_PITCH = HERO_BOX + 12;
/** The columns' left edges inside the window's content, and how far the rear stands behind the front. */
export const FRONT_X = 132;
export const REAR_DX = 152;
const HEAD_HEIGHT = 40;
const WIDTH = 460;
const PLACEHOLDER_COLORS = [0x4488ff, 0xff4444, 0x44ff44, 0xffff44, 0xff88ff];

/** A hero's set row (the type `Character.row` holds). */
type Row = NonNullable<Character['row']>;

export interface FormationEntry { hero: Character; row: Row }

export class FormationPicture extends Container {
  private readonly window: Window;
  private readonly slots = new Container({ label: 'formationSlots' });
  private rows: Row[] = [];
  private marks = new Graphics();
  private marked = -1;

  constructor(x: number, y: number, size: number) {
    super();
    this.window = new Window({ x, y, width: WIDTH, height: HEAD_HEIGHT + size * SLOT_PITCH + 56 });
    this.addChild(this.window);
    const cx = this.window.contentX, cy = this.window.contentY;
    for (const [label, lx] of [['Foes', 0], ['Front', FRONT_X], ['Rear', FRONT_X + REAR_DX]] as const) {
      const t = new BitmapText({ text: label, style: nesStyle(label === 'Foes' ? 0x8888aa : 0xffffff) });
      t.position.set(cx + lx, cy);
      this.window.addChild(t);
    }
    // an arrow toward the enemies' side, and the line between the two rows
    const g = new Graphics();
    g.poly([cx + 24, cy + HEAD_HEIGHT + 30, cx + 48, cy + HEAD_HEIGHT + 16, cx + 48, cy + HEAD_HEIGHT + 44]).fill(0x8888aa);
    g.rect(cx + FRONT_X + REAR_DX - 20, cy + HEAD_HEIGHT, 2, size * SLOT_PITCH).fill(0x444466);
    this.window.addChild(g);
    this.slots.position.set(cx, cy + HEAD_HEIGHT);
    this.window.addChild(this.slots);
  }

  /** The row each hero is drawn in, in party order. */
  get shownRows(): readonly Row[] { return this.rows; }

  /** The left edge of hero i's box in the picture (window content px). */
  heroX(i: number): number { return FRONT_X + (this.rows[i] === 'rear' ? REAR_DX : 0); }

  /** The hero the cursor's underline is under (-1 before the first show). */
  get markedIndex(): number { return this.marked; }

  /** Redraws the party; `cursor` is underlined, `picked` (the first of a swap) is marked. */
  show(entries: readonly FormationEntry[], cursor: number, picked = -1): void {
    for (const child of this.slots.removeChildren()) child.destroy();
    this.rows = entries.map((e) => e.row);
    entries.forEach(({ hero }, i) => {
      const pic = heroPicture(hero, i, this.heroX(i), i * SLOT_PITCH + HERO_BOX);
      pic.label = 'hero';
      this.slots.addChild(pic);
    });
    this.marks = new Graphics({ label: 'marks' });
    this.slots.addChild(this.marks);
    this.setCursor(cursor, picked);
  }

  /** Moves the marks alone (the cursor went up or down): `cursor` underlined in white, `picked` in yellow. */
  setCursor(cursor: number, picked = -1): void {
    this.marked = cursor;
    this.marks.clear();
    for (const i of new Set([cursor, picked])) {
      if (i < 0 || i >= this.rows.length) continue;
      this.marks.rect(this.heroX(i) + 8, i * SLOT_PITCH + HERO_BOX + 2, HERO_BOX - 16, 4).fill(i === picked ? 0xffff44 : 0xffffff);
    }
  }
}

/** A hero's ready frame with its feet on `feetY` and its body box at `x`; a coloured box without battle art. */
function heroPicture(hero: Character, i: number, x: number, feetY: number): Container {
  const art = characterAtlas.getBattleFrames(hero.classData.id);
  if (!art) {
    const g = new Graphics();
    g.rect(16, 16, HERO_BOX - 32, HERO_BOX - 16).fill(PLACEHOLDER_COLORS[i % PLACEHOLDER_COLORS.length]);
    g.position.set(x, feetY - HERO_BOX);
    return g;
  }
  const s = art.scale * PICTURE_SCALE;
  const sprite = new Sprite(art.frames[0]);
  sprite.scale.set(PICTURE_SCALE);
  sprite.position.set(x - (art.body?.x ?? 0) * s, feetY - (art.footRow + 1) * s);
  return sprite;
}
