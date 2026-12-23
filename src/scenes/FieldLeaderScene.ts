import { Container, BitmapText } from 'pixi.js';
import type { Scene } from '../types/index.js';
import type { Game } from '../core/Game.js';
import type { Character } from '../entities/Character.js';
import { Window } from '../ui/Window.js';
import { LEADER_MARK } from '../ui/PartyPanel.js';
import { Menu, type MenuItem } from '../ui/Menu.js';
import { NES_FONT } from '../ui/NESFont.js';
import { NAME_MAX_LENGTH } from '../ui/NameEntryGrid.js';
import { fieldLeadMember } from './exploration/FieldPlayer.js';
import { SCREEN_MARGIN, FONT_SIZE, MENU_LINE_HEIGHT, WINDOW_PADDING } from '../core/LayoutConstants.js';

/** One row: the name, the class and, on the member the field sprite shows, `LEADER`. */
export function leaderRowLabel(member: Character, leads: boolean): string {
  const name = member.name.slice(0, NAME_MAX_LENGTH).padEnd(NAME_MAX_LENGTH + 1);
  return `${name}${member.classData.name}${leads ? `  ${LEADER_MARK}` : ''}`;
}

/**
 * Field menu > Leader (QOL leader, user request 2026-12-03): choose which member walks the field without changing
 * the marching order. A separate screen rather than a mode of Order, whose confirm already starts a swap: here one
 * press picks the leader and closes. The field sprite follows on resume (ExplorationScene `refreshLeader`, E10).
 */
export class FieldLeaderScene implements Scene {
  readonly container = new Container();
  private game: Game;
  private window: Window;
  private menu!: Menu;

  constructor(game: Game) {
    this.game = game;
    this.window = new Window({ x: SCREEN_MARGIN, y: SCREEN_MARGIN, width: 720,
      height: FONT_SIZE + 12 + 4 * MENU_LINE_HEIGHT + 2 * WINDOW_PADDING });
    const title = new BitmapText({ text: 'Lead on the field:', style: { fontFamily: NES_FONT, fontSize: FONT_SIZE, fill: 0xffffff } });
    title.position.set(this.window.contentX, this.window.contentY);
    this.window.addChild(title);
    this.container.addChild(this.window);
  }

  enter(): void {
    if (this.menu) this.window.removeChild(this.menu);
    const lead = fieldLeadMember(this.game.party);
    const members = this.game.party.all;
    this.window.resize(720, FONT_SIZE + 12 + Math.max(4, members.length) * MENU_LINE_HEIGHT + 2 * WINDOW_PADDING);   // pass RE1: five rows
    const items: MenuItem[] = members.map((c, i) => ({ label: leaderRowLabel(c, c === lead), value: String(i) }));
    this.menu = new Menu({
      items,
      x: this.window.contentX,
      y: this.window.contentY + FONT_SIZE + 12,
      initialIndex: Math.max(0, lead ? members.indexOf(lead) : 0),
      onSelect: (item) => this.choose(Number(item.value)),
      onCancel: () => this.game.scenes.pop(),
    });
    this.window.addChild(this.menu);
  }

  /** The cursor's row. */
  get cursorIndex(): number { return this.menu.selectedIndex; }

  private choose(index: number): void {
    this.game.party.setFieldLeader(index);
    this.game.scenes.pop();
  }

  update(_dt: number): void {
    this.menu.update(this.game.input);
  }

  onPause(): void {}
  onResume(): void {}
  exit(): void {}
}
