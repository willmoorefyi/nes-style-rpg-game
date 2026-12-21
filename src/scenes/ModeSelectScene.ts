import { BitmapText, Container, Graphics } from 'pixi.js';
import type { Scene, SceneName } from '../types/index.js';
import type { Game } from '../core/Game.js';
import { Window } from '../ui/Window.js';
import { Menu } from '../ui/Menu.js';
import { NES_FONT } from '../ui/NESFont.js';
import { GAME_WIDTH, GAME_HEIGHT, FONT_SIZE, WINDOW_PADDING } from '../core/LayoutConstants.js';
import { RemixWorld } from '../data/remix/RemixWorld.js';
import type { GameMode } from '../types/remix.js';

/** The two modes as the screen words them (pass RP, docs/REMIX_PLACEMENT_PLAN.md 2). */
export const MODE_CHOICES: ReadonlyArray<{ mode: GameMode; label: string; lines: [string, string] }> = [
  { mode: 'classic', label: 'Classic', lines: ['The quest as it was: the old shops and chests.', 'New classes use the gear of the class they copy.'] },
  { mode: 'remix', label: 'Remix', lines: ['New arms and armour in shops, chests and spoils.', 'Five heroes, one of each class. Stronger foes.'] },
];
/** Pass RP2: said under the window. */
export const MODE_NOTE = 'The mode is fixed for the save.';

/**
 * New Game > the mode select: Classic or Remix. The choice is `game.nextGameMode`, which the party creation's
 * `resetState()` takes; the mode is also applied here (pass RP2), since the party creation reads the class records
 * before it resets the game. Cancel goes back to the title. Remix is greyed out when its files did not load.
 */
export class ModeSelectScene implements Scene {
  readonly container = new Container();
  private menu!: Menu;
  private leaving = false;

  constructor(private readonly game: Game) {}

  enter(): void {
    this.leaving = false;
    this.container.removeChildren();
    const bg = new Graphics();
    bg.rect(0, 0, GAME_WIDTH, GAME_HEIGHT);
    bg.fill(0x000000);
    this.container.addChild(bg);
    const head = new BitmapText({ text: 'Choose a mode', style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: 0xffffff } });
    head.anchor.set(0.5);
    head.position.set(GAME_WIDTH / 2, 260);
    this.container.addChild(head);

    const rowHeight = 144;
    const win = new Window({ x: 360, y: 340, width: 1200, height: MODE_CHOICES.length * rowHeight + 2 * WINDOW_PADDING });
    this.menu = new Menu({
      items: MODE_CHOICES.map((c) => ({ label: c.label, value: c.mode, enabled: c.mode === 'classic' || RemixWorld.available })),
      x: win.contentX,
      y: win.contentY,
      lineHeight: rowHeight,
      onSelect: (item) => this.choose(item.value as GameMode),
      onCancel: () => this.leave('title'),
      eventBus: this.game.events,
    });
    win.addChild(this.menu);
    MODE_CHOICES.forEach((c, i) => {
      const text = new BitmapText({ text: c.lines.join('\n'), style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: 0xaaaaaa } });
      text.position.set(win.contentX + 280, win.contentY + i * rowHeight);
      win.addChild(text);
    });
    this.container.addChild(win);
    const note = new BitmapText({ text: MODE_NOTE, style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: 0xaaaaaa } });
    note.anchor.set(0.5);
    note.position.set(GAME_WIDTH / 2, 340 + MODE_CHOICES.length * rowHeight + 2 * WINDOW_PADDING + 60);
    this.container.addChild(note);
  }

  update(_dt: number): void {
    if (!this.leaving) this.menu.update(this.game.input);
  }

  private choose(mode: GameMode): void {
    this.game.nextGameMode = mode;
    RemixWorld.apply(mode);
    this.leave('partyCreation');
  }

  private leave(scene: SceneName): void {
    if (this.leaving) return;
    this.leaving = true;
    Promise.resolve(this.game.scenes.switchTo(scene)).catch((err: unknown) => {
      console.error(`Mode select: failed to open ${scene}:`, err);
      this.leaving = false;
    });
  }

  onPause(): void {}
  onResume(): void { this.leaving = false; }

  exit(): void {
    this.container.removeChildren();
  }
}
