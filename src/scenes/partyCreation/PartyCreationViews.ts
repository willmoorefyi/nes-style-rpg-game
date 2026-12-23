import { Container, BitmapText, Sprite, type Texture } from 'pixi.js';
import type { CharacterClassData } from '../../types/index.js';
import { Window } from '../../ui/Window.js';
import { classLabel } from '../../data/classLabel.js';
import { NES_FONT } from '../../ui/NESFont.js';
import { GAME_WIDTH, FONT_SIZE, SCREEN_MARGIN, LINE_HEIGHT } from '../../core/LayoutConstants.js';

/** Default name per base class; NameEntryGrid's uniqueDefaultName adds 2, 3... for repeats. */
export const DEFAULT_NAMES: Record<string, string> = {
  dark_fighter_hero: 'DARK',   // pass CD-K
  landsknecht: 'LANZ',   // pass CL
  warrior: 'FGHTR',
  thief: 'THIEF',
  monk: 'MONK',
  white_mage: 'W.MAG',
  black_mage: 'B.MAG',
  red_mage: 'R.MAG',
  barbarian: 'BARB',
  jester: 'JESTR',
  automaton: 'GEARS',
  gravity_adept: 'GRAV',
  aeronaut: 'AERO',
  dancer_hero: 'DANCR',
  diver: 'DIVER',
  witch_hunter: 'WITCH',
  clockmaker: 'CLOCK',
  tinker: 'TINKR',
  apothecary: 'APOTH',
  fencer: 'FENC',
  bard: 'BARD',
  shieldmaiden: 'MAIDN',
  arquebusier: 'ARQB',
  scholar_hero: 'SCHLR',
  rune_knight: 'RUNE',
  warlock: 'WRLK',
  beastmaster: 'BEAST',
  shaman: 'SHAMN',
  legionnaire: 'LEGN',
  hunter: 'HUNT',
  cleric: 'CLER',
  ronin: 'RONIN',
};

function label(text: string, x: number, y: number, fill = 0xffffff): BitmapText {
  const t = new BitmapText({ text, style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill } });
  t.position.set(x, y);
  return t;
}

/**
 * One slot of the strip: `1:ROLF WAR` once named, `3:B.M WHM` while being named (the name typed so far, `----`
 * while it is empty), `4:----` before a class (N1).
 */
export function slotText(i: number, names: readonly string[], classes: readonly CharacterClassData[], typed = ''): string {
  const cls = classes[i] ? ` ${classLabel(classes[i])}` : '';
  if (i < names.length) return `${i + 1}:${names[i]}${cls}`;
  return cls ? `${i + 1}:${typed || '----'}${cls}` : `${i + 1}:----`;
}

/** The four slots along the top: chosen names and classes, the current slot in yellow. */
export class SlotStrip extends Container {
  private readonly labels: BitmapText[] = [];

  constructor(
    private readonly names: readonly string[],
    private readonly classes: readonly CharacterClassData[],
    private readonly currentSlot: number,
    size = 4,
  ) {
    super();
    this.position.set(SCREEN_MARGIN, 72);
    for (let i = 0; i < size; i++) {
      const t = label(slotText(i, names, classes), i * Math.floor(1760 / size), 0, i === currentSlot ? 0xffff00 : 0xffffff);
      this.labels.push(t);
      this.addChild(t);
    }
  }

  /** Show the name being typed in the current slot. */
  setTyped(typed: string): void {
    const t = this.labels[this.currentSlot];
    if (!t) return;
    const text = slotText(this.currentSlot, this.names, this.classes, typed);
    if (t.text !== text) t.text = text;
  }
}

export function buildSlotDisplay(names: readonly string[], classes: readonly CharacterClassData[], currentSlot: number, size = 4): SlotStrip {
  return new SlotStrip(names, classes, currentSlot, size);
}

/** The header line: the slot being filled of `size` (pass RE1: 5 in Remix, where each class line joins once). */
export function creationHeader(slot: number, size: number, naming: string | null, onePerLine = false): string {
  if (slot >= size) return 'Confirm your party';
  if (naming) return `Name the ${naming} (slot ${slot + 1}/${size})`;
  return `Choose class for slot ${slot + 1}/${size}${onePerLine ? ' (one hero of each class)' : ''}`;
}

/** The party summary on the confirm screen: name, class and HP per member. */
export function buildPartySummary(classes: readonly CharacterClassData[], names: readonly string[]): Window {
  const win = new Window({ x: SCREEN_MARGIN, y: 120, width: GAME_WIDTH - 2 * SCREEN_MARGIN, height: 500 });
  classes.forEach((cls, i) => {
    win.addChild(label(`${names[i]}  ${cls.name}  HP:${cls.baseStats.hp}`, win.contentX, win.contentY + i * 48));
  });
  return win;
}

/** How an oversize battle frame (pass CL / CD-K) sits: its body box (native px), feet row and art scale. */
export interface PreviewAnchor { body: { x: number; w: number }; footRow: number; scale: number; top?: number }

/** The 80 x 80 preview's feet row (native) and scale: an oversize preview stands on the same feet line. */
/** The class menu's visible rows: its 800 px window less the padding holds 20 lines of 36 px; more classes scroll. */
export const CLASS_ROWS = 20;

const PREVIEW_FOOT = 76;
const PREVIEW_SCALE = 2;

/** The class preview panel beside the class menu, with the class's battle `ready` pose when the art is loaded. An
 *  80 x 80 class's pose stays at the content's top-left; an oversize class (`anchor`: a lance or a thrust past its
 *  body box) is centred by its body box in the panel, its feet on the 80 x 80 preview's feet line, so the overhanging
 *  weapon never pushes the figure aside (play-test note, pass CD-K); a weapon that would rise over the stat lines
 *  (`top`: the art's highest opaque row) lowers the figure instead. A copy class (`copyOf`, plan 17) names the classic
 *  class it plays as (`copyName`) on the second line, blank for an original. */
export function buildClassPreview(cls: CharacterClassData, pose: Texture | null = null,
  anchor: PreviewAnchor | null = null, copyName?: string): Window {
  const win = new Window({ x: 0, y: 0, width: 600, height: 800 });
  const lines = [
    cls.name,
    copyName ? `Plays as: ${copyName}` : '',
    `HP:${cls.baseStats.hp}  STR:${cls.baseStats.strength}`,
    `AGI:${cls.baseStats.agility} INT:${cls.baseStats.intelligence}`,
    `VIT:${cls.baseStats.vitality} LCK:${cls.baseStats.luck}`,
    '',
    `Magic: W${cls.spellLevels.white}/B${cls.spellLevels.black}`,
  ];
  lines.forEach((line, i) => win.addChild(label(line, win.contentX, win.contentY + i * LINE_HEIGHT)));
  if (pose) {
    const sprite = new Sprite(pose);
    sprite.label = 'classPose';
    const top = win.contentY + (lines.length + 1) * LINE_HEIGHT;
    if (anchor) {
      const feet = top + (PREVIEW_FOOT + 1) * PREVIEW_SCALE;
      sprite.position.set(Math.round(600 / 2 - (anchor.body.x + anchor.body.w / 2) * anchor.scale),
        Math.max(feet - (anchor.footRow + 1) * anchor.scale, top - (anchor.top ?? 0) * anchor.scale));   // never over the stats
    } else {
      sprite.position.set(win.contentX, top);
    }
    win.addChild(sprite);
  }
  return win;
}
