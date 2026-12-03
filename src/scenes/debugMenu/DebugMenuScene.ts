import { BitmapText, Container, Graphics } from 'pixi.js';
import type { Scene } from '../../types/index.js';
import type { Game } from '../../core/Game.js';
import { Window } from '../../ui/Window.js';
import { Menu } from '../../ui/Menu.js';
import { NES_FONT } from '../../ui/NESFont.js';
import { FONT_SIZE, FONT_SIZE_LG, GAME_HEIGHT, GAME_WIDTH } from '../../core/LayoutConstants.js';
import { DebugScenarioLoader, type DebugScenario } from '../../systems/DebugScenarioLoader.js';
import {
  debugMenuSession, debugRows, helpLines, pageIndex, rowLabel, type DebugMenuSession, type DebugRow,
} from './debugMenuModel.js';

const LINE_HEIGHT = 40;
const VISIBLE_ROWS = 18;

/**
 * The dev-only debug menu (QOL debug, user request 2026-12-03): Title > Debug lists the battle sandbox, then every
 * scenario of debug-scenarios.yaml. Up / down move (wrapping), left / right page by 10, confirm opens the sandbox or
 * runs the scenario through `DebugScenarioLoader.run` (the `?scenario=<id>` path), cancel goes back to the title.
 * A battle scenario pushes its battle over this scene, so the battle's end comes back here; a field one switches to
 * the field. The `?scenario=` and `?sandbox=` deep links bypass this list (TitleScene).
 */
export class DebugMenuScene implements Scene {
  readonly container = new Container();
  private scenarios: DebugScenario[] = [];
  private rows: DebugRow[] = [];
  private menu: Menu | null = null;
  private help: BitmapText[] = [];
  private ready = false;
  /** A choice is on its way: further confirms are ignored until it fails or the scene resumes. */
  private starting = false;

  constructor(private readonly game: Game, private readonly session: DebugMenuSession = debugMenuSession) {}

  async enter(): Promise<void> {
    this.ready = false;
    this.starting = false;
    this.menu = null;
    this.container.removeChildren();
    this.container.visible = true;
    const bg = new Graphics();
    bg.rect(0, 0, GAME_WIDTH, GAME_HEIGHT);
    bg.fill(0x000000);
    this.container.addChild(bg, this.text('DEBUG (dev)', 80, 40, FONT_SIZE_LG));
    try {
      this.scenarios = await new DebugScenarioLoader(this.game).loadScenarios();
      if (!Array.isArray(this.scenarios)) throw new Error('debug-scenarios.yaml is not a list');
    } catch (err) {
      console.error('Debug menu: cannot load the debug scenarios', err);
      this.scenarios = [];
    }
    this.rows = debugRows(this.scenarios);
    this.render();
    this.ready = true;
  }

  /** The rows' labels, the cursor row and the help lines (tests and tools). */
  get rowLabels(): string[] { return this.rows.map(rowLabel); }
  get selectedIndex(): number { return this.menu?.selectedIndex ?? 0; }
  get helpText(): string { return this.help.map((t) => t.text).join('\n'); }

  update(_dt: number): void {
    if (!this.ready || this.starting || !this.menu) return;
    const input = this.game.input;
    const dir = input.isJustPressed('left') ? -1 : input.isJustPressed('right') ? 1 : 0;
    if (dir !== 0) {
      this.menu.setIndex(pageIndex(this.menu.selectedIndex, dir, this.rows.length));
      this.game.events.emit('cursorMove', {});
    } else {
      this.menu.update(input);
    }
    this.refreshHelp();
  }

  private render(): void {
    const win = new Window({ x: 60, y: 100, width: 1800, height: VISIBLE_ROWS * LINE_HEIGHT + 48 });
    this.menu = new Menu({
      items: this.rows.map((r) => ({ label: rowLabel(r), value: r.id })),
      x: win.contentX,
      y: win.contentY,
      lineHeight: LINE_HEIGHT,
      maxVisible: VISIBLE_ROWS,
      initialIndex: Math.min(this.session.lastIndex, this.rows.length - 1),
      eventBus: this.game.events,
      onSelect: (_item, i) => this.pick(i),
      onCancel: () => this.back(),
    });
    win.addChild(this.menu);
    this.container.addChild(win);
    const helpY = 100 + VISIBLE_ROWS * LINE_HEIGHT + 48 + 16;
    this.help = [this.text('', 80, helpY, FONT_SIZE, 0xffff80), this.text('', 80, helpY + 34)];
    this.container.addChild(...this.help);
    this.container.addChild(this.text(
      `Up/Down: row   Left/Right: page   Z: run   X: Title   (${this.scenarios.length} scenarios)`,
      80, helpY + 80, FONT_SIZE, 0xaaaaaa));
    this.refreshHelp();
  }

  private refreshHelp(): void {
    const row = this.rows[this.selectedIndex];
    if (!row || this.help.length < 2) return;
    const [a, b] = helpLines(row);
    if (this.help[0].text !== a) this.help[0].text = a;
    if (this.help[1].text !== b) this.help[1].text = b;
  }

  private pick(index: number): void {
    if (this.starting) return;
    const row = this.rows[index];
    if (!row) return;
    this.starting = true;
    this.session.lastIndex = index;
    const failed = (what: string) => (err: unknown) => {
      console.error(what, err);
      this.starting = false;
    };
    if (row.kind === 'sandbox') {
      Promise.resolve(this.game.scenes.push('debugSandbox')).catch(failed('Debug menu: cannot open the sandbox:'));
      return;
    }
    const scenario = this.scenarios.find((s) => s.id === row.id);
    if (!scenario) {
      failed('Debug menu: no scenario')(row.id);
      return;
    }
    new DebugScenarioLoader(this.game).run(scenario)
      .catch(failed(`Debug menu: scenario ${scenario.id} failed to start:`));
  }

  private back(): void {
    if (this.starting) return;
    this.starting = true;
    Promise.resolve(this.game.scenes.pop()).catch((err: unknown) => {
      console.error('Debug menu: cannot go back to the title', err);
      this.starting = false;
    });
  }

  private text(s: string, x: number, y: number, size = FONT_SIZE, fill = 0xffffff): BitmapText {
    const t = new BitmapText({ text: s, style: { fontFamily: NES_FONT, fontSize: size, fill } });
    t.position.set(x, y);
    return t;
  }

  onPause(): void {}

  /** Back from a battle scenario or the sandbox: take choices again. */
  onResume(): void {
    this.starting = false;
  }

  exit(): void {
    this.menu = null;
    this.help = [];
    this.container.removeChildren();
  }
}
