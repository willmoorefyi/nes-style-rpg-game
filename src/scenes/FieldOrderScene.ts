import { Container } from 'pixi.js';
import type { Scene } from '../types/index.js';
import type { Game } from '../core/Game.js';
import { Window } from '../ui/Window.js';
import { Menu, type MenuItem } from '../ui/Menu.js';
import { SCREEN_MARGIN } from '../core/LayoutConstants.js';
import { RemixWorld } from '../data/remix/RemixWorld.js';
import { defaultRow } from '../battle/remix/remixRows.js';
import { FormationPicture } from './fieldOrder/FormationPicture.js';

const WINDOW_WIDTH = 500;
/** The gap between the list and the Remix formation picture. */
const PICTURE_GAP = 24;

type Phase = 'selectFirst' | 'selectSecond';

export class FieldOrderScene implements Scene {
  readonly container = new Container();
  private game: Game;
  private window: Window;
  private menu!: Menu;
  private phase: Phase = 'selectFirst';
  private firstIdx = -1;
  /** Remix only: the picture of who stands in the front and who in the rear. */
  private picture: FormationPicture | null = null;

  constructor(game: Game) {
    this.game = game;
    this.window = new Window({ x: SCREEN_MARGIN, y: SCREEN_MARGIN, width: WINDOW_WIDTH, height: 300 });
    this.container.addChild(this.window);
  }

  enter(): void {
    this.phase = 'selectFirst';
    this.firstIdx = -1;
    if (this.picture) {
      this.container.removeChild(this.picture);
      this.picture.destroy({ children: true });
      this.picture = null;
    }
    if (RemixWorld.rules?.battle?.rows) {   // Classic has no rows: its screen is the list alone
      this.picture = new FormationPicture(SCREEN_MARGIN + WINDOW_WIDTH + PICTURE_GAP, SCREEN_MARGIN, this.game.party.all.length);
      this.container.addChild(this.picture);
    }
    this.buildMenu(0);
  }

  /** The Remix formation picture; null in Classic. */
  get formation(): FormationPicture | null { return this.picture; }

  /** The cursor's row. */
  get cursorIndex(): number { return this.menu.selectedIndex; }

  /** `cursor`: the row the rebuilt menu starts on, so the cursor stays where the player picked (E10). */
  private buildMenu(cursor: number): void {
    if (this.menu) this.window.removeChild(this.menu);
    const rows = RemixWorld.rules?.battle?.rows;   // step B4: in Remix each hero's battle row shows, left / right changes it
    const items: MenuItem[] = this.game.party.all.map((c, i) => ({
      label: (this.firstIdx === i ? `>${c.name}<` : c.name) + (rows ? `  ${defaultRow(c, rows) === 'rear' ? 'Rear' : 'Front'}` : ''),
      value: String(i),
    }));
    this.menu = new Menu({
      items,
      x: this.window.contentX,
      y: this.window.contentY,
      initialIndex: cursor,
      onSelect: (item) => this.onSelect(Number(item.value)),
      onCancel: () => this.onCancel(),
    });
    this.window.addChild(this.menu);
    if (rows) this.picture?.show(this.game.party.all.map((hero) => ({ hero, row: defaultRow(hero, rows) })), cursor, this.firstIdx);
  }

  private onSelect(idx: number): void {
    if (this.phase === 'selectFirst') {
      this.firstIdx = idx;
      this.phase = 'selectSecond';
      this.buildMenu(idx);
    } else {
      if (idx !== this.firstIdx) this.game.party.swap(this.firstIdx, idx);
      this.phase = 'selectFirst';
      this.firstIdx = -1;
      this.buildMenu(idx);
    }
  }

  private onCancel(): void {
    if (this.phase === 'selectSecond') {
      const cursor = this.firstIdx;
      this.phase = 'selectFirst';
      this.firstIdx = -1;
      this.buildMenu(cursor);
    } else {
      this.game.scenes.pop();
    }
  }

  update(_dt: number): void {
    const { input, party } = this.game;
    const rows = RemixWorld.rules?.battle?.rows;
    if (rows && (input.isJustPressed('left') || input.isJustPressed('right'))) {
      const hero = party.all[this.menu.selectedIndex];
      hero.row = defaultRow(hero, rows) === 'rear' ? 'front' : 'rear';
      this.buildMenu(this.menu.selectedIndex);
      return;
    }
    const before = this.menu.selectedIndex;
    this.menu.update(input);
    // up / down moves the list's arrow without a rebuild: the picture's underline follows it
    if (this.picture && this.menu.selectedIndex !== before) this.picture.setCursor(this.menu.selectedIndex, this.firstIdx);
  }

  onPause(): void {}
  onResume(): void {}

  exit(): void {}
}
