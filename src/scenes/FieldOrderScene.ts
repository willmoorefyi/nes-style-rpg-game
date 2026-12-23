import { Container } from 'pixi.js';
import type { Scene } from '../types/index.js';
import type { Game } from '../core/Game.js';
import { Window } from '../ui/Window.js';
import { Menu, type MenuItem } from '../ui/Menu.js';
import { SCREEN_MARGIN } from '../core/LayoutConstants.js';
import { RemixWorld } from '../data/remix/RemixWorld.js';
import { defaultRow } from '../battle/remix/remixRows.js';

type Phase = 'selectFirst' | 'selectSecond';

export class FieldOrderScene implements Scene {
  readonly container = new Container();
  private game: Game;
  private window: Window;
  private menu!: Menu;
  private phase: Phase = 'selectFirst';
  private firstIdx = -1;

  constructor(game: Game) {
    this.game = game;
    this.window = new Window({ x: SCREEN_MARGIN, y: SCREEN_MARGIN, width: 500, height: 300 });
    this.container.addChild(this.window);
  }

  enter(): void {
    this.phase = 'selectFirst';
    this.firstIdx = -1;
    this.buildMenu(0);
  }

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
    this.menu.update(input);
  }

  onPause(): void {}
  onResume(): void {}

  exit(): void {}
}
