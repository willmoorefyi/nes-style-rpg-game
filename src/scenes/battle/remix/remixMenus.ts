/**
 * The Remix battle's menus (docs/REMIX_ATB_CORE_PLAN.md 1.2, 1.3, 3): the command menu of the first ready hero, opened
 * while actions play; the classic spell and item lists and the target cursor. A list or a cursor stops battle time
 * (`stopsTime`); the root menu does not. `select` hands the menu to the next ready hero; cancel at the root sends the
 * hero to the end of the ready list. The menu closes by itself when its hero is no longer ready (fell, asleep).
 */
import { BitmapText } from 'pixi.js';
import type { BattleCommand } from '../../../battle/BattleCommands.js';
import type { RemixBattleMachine } from '../../../battle/remix/RemixBattleMachine.js';
import type { EventBus } from '../../../core/EventBus.js';
import type { InputManager } from '../../../core/InputManager.js';
import type { SpellData } from '../../../types/index.js';
import type { RemixAbility } from '../../../types/remix.js';
import { Menu } from '../../../ui/Menu.js';
import { NES_FONT } from '../../../ui/NESFont.js';
import type { Window } from '../../../ui/Window.js';
import type { ActiveHeroMarker } from '../ActiveHeroMarker.js';
import type { BattleDisplayManager } from '../BattleDisplayManager.js';
import type { BattleFieldTargeting } from '../BattleFieldTargeting.js';
import { AbilityMenu, abilityLabel, abilityVerb, listedAbilities } from './remixAbilityMenu.js';
import { BattleListMenus, canOpenItems, canOpenSpells } from '../BattleListMenus.js';
import { PANEL_FONT, type BattleSceneConfig } from '../BattleSceneTypes.js';
import { NOTICE_FRAMES, holdFrames } from '../battleTiming.js';

export type MenuState = 'closed' | 'command' | 'side' | 'target' | 'spell_ui' | 'item_ui' | 'ability_ui' | 'notice';
/** The commands on the root menu's side keys, as in the 16-bit sequels: left offers Row, right offers Defend. */
export type SideCommand = 'row' | 'defend';
/** Frames after the menu opens during which confirm is ignored (a press meant for the hero before). */
export const MENU_CONFIRM_GUARD = 10;
const TITLE_PITCH = 40;
const HINT_Y = 196;   // under the four rows, inside the command window
const DIM = 0x8888aa;

export interface MenuHost {
  machine: RemixBattleMachine;
  config: BattleSceneConfig;
  spells: SpellData[];
  events: EventBus;
  input: InputManager;
  commandWindow: Window;
  listWindow: Window;
  display: BattleDisplayManager;
  targeting: BattleFieldTargeting;
  activeHero: ActiveHeroMarker;
  /** A one-off line ("Silenced."), or null to take it down. */
  notice(text: string | null): void;
  /** The target cursor of the hero choosing is on `targetId` (null: taken down); `last`: the cursor is gone. A
   *  Surrounded fight turns the hero to the enemy under it (remixField.ts `look`). */
  look?(heroId: string, targetId: string | null, last?: boolean): void;
}

export class RemixMenus {
  private phase: MenuState = 'closed';
  private hero: string | null = null;
  private guard = 0;
  private noticeTimer = 0;
  private readonly menu: Menu;
  private readonly title: BitmapText;
  private readonly hint: BitmapText;
  private readonly sideRow: BitmapText;
  private side: SideCommand | null = null;
  /** The open hero's abilities on the second row (a class with no spells; abilities step A4): one is the row itself,
   *  two or more open `abilityList`; none: the row is Magic. */
  private abilities: RemixAbility[] = [];
  private readonly abilityList: AbilityMenu;
  private readonly lists: BattleListMenus;

  constructor(private readonly host: MenuHost) {
    const { commandWindow: w, machine, config } = host;
    this.title = new BitmapText({ text: '', style: { fontFamily: NES_FONT, fontSize: PANEL_FONT, fill: 0xffff88 } });
    this.title.position.set(w.contentX, w.contentY);
    this.menu = new Menu({
      items: [{ label: 'Fight', value: 'fight' }, { label: 'Magic', value: 'magic' }, { label: 'Item', value: 'item' },
        { label: 'Run', value: 'run', enabled: config.canRun ?? true }],
      x: w.contentX, y: w.contentY + TITLE_PITCH, eventBus: host.events,
      onSelect: (item) => this.choose(item.value), onCancel: () => this.defer(),
    });
    const text = (fill: number, y: number): BitmapText => {
      const t = new BitmapText({ text: '', style: { fontFamily: NES_FONT, fontSize: PANEL_FONT, fill } });
      t.position.set(w.contentX, w.contentY + y);
      return t;
    };
    this.hint = text(DIM, HINT_Y);
    this.hint.text = [this.sides.row ? '<Row' : '', this.sides.defend ? 'Defend>' : ''].filter(Boolean).join('  ');
    this.sideRow = text(0xffffff, TITLE_PITCH);
    w.addChild(this.title, this.menu, this.hint, this.sideRow);
    this.title.visible = this.menu.visible = this.hint.visible = this.sideRow.visible = false;
    this.abilityList = new AbilityMenu(w, host.events, w.contentX, w.contentY + TITLE_PITCH);
    const menus = this;
    this.lists = new BattleListMenus({
      battle: {
        get currentCommandActorId() { return menus.hero; },
        get livingEnemies() { return machine.livingEnemies; },
        reservedItems: (id) => (config.inventory?.getQuantity(id) ?? 0) - machine.freeItems(id),
        itemReadyIn: (id) => machine.itemReadyIn(id),
      },
      config, spells: host.spells, events: host.events, listWindow: host.listWindow,
      showNotice: (text) => this.showNotice(text),
      enterFieldTargeting: (isParty, revive, onConfirm, onCancel, initialId) => this.aim(isParty, revive, onConfirm, onCancel, initialId),
      submit: (command) => this.submit(command),
      setState: (state) => { this.phase = state; },
      openList: (list) => { host.display.enemyList.visible = false; host.listWindow.addChild(list); this.menu.visible = false; },
      closeList: (list) => { host.listWindow.removeChild(list); host.display.enemyList.visible = true; this.menu.visible = this.hero !== null; },
    });
  }

  get state(): MenuState { return this.phase; }
  /** The battle id of the hero whose menu is open, or null. */
  get heroId(): string | null { return this.hero; }
  /** A list or a target cursor is open: battle time waits. */
  get stopsTime(): boolean { return this.phase === 'target' || this.phase === 'spell_ui' || this.phase === 'item_ui' || this.phase === 'ability_ui'; }
  get commandMenu(): Menu { return this.menu; }
  /** The side command on offer (state `side`), the hint line, and which side keys this battle has. */
  get sideCommand(): SideCommand | null { return this.side; }
  get hintText(): BitmapText { return this.hint; }
  get sides(): Record<SideCommand, boolean> {
    const { rows, marks } = this.host.machine;
    return { row: rows.on && rows.formation !== 'surrounded', defend: marks.canDefend };
  }
  get listedItemIds(): readonly string[] { return this.lists.listedItemIds; }
  /** The open hero's ability row when it has just one, or null (its second row is Magic or opens the list). */
  get abilityRow(): RemixAbility | null { return this.abilities.length === 1 ? this.abilities[0] : null; }
  /** The open ability list (state `ability_ui`), or null. */
  get abilityMenu(): Menu | null { return this.abilityList.list; }

  update(dt: number): void {
    const { machine, input } = this.host;
    if (this.hero && (!machine.ready.includes(this.hero) || machine.livingEnemies.length === 0)) this.close();
    if (this.phase === 'closed') {
      if (machine.ready.length === 0 || machine.livingEnemies.length === 0) return;
      this.open(machine.ready[0]);
    }
    switch (this.phase) {
      case 'command':
        if (input.isJustPressed('select')) { this.defer(); break; }
        this.guard -= dt;
        if (input.isJustPressed('left') && this.sides.row) { this.offer('row'); break; }
        if (input.isJustPressed('right') && this.sides.defend) { this.offer('defend'); break; }
        if (this.guard <= 0 || !input.isJustPressed('confirm')) this.menu.update(input);
        break;
      case 'side':
        if (input.isJustPressed('confirm') && this.hero && this.side) this.submit({ type: this.side, actorId: this.hero });
        else if (input.isJustPressed('cancel') || input.isJustPressed(this.side === 'row' ? 'right' : 'left')) this.offer(null);
        break;
      case 'target':
        this.host.targeting.updateFieldTargeting();
        this.host.targeting.updateTargetVisuals();
        this.look();
        break;
      case 'spell_ui': this.lists.updateSpells(input); break;
      case 'item_ui': this.lists.updateItems(input); break;
      case 'ability_ui': this.abilityList.update(input); break;
      case 'notice':
        this.noticeTimer -= dt;
        if (this.noticeTimer <= 0 || input.isJustPressed('confirm')) { this.host.notice(null); this.phase = 'command'; this.guard = MENU_CONFIRM_GUARD; }
        break;
    }
  }

  /** Take every menu down (the hero is no longer ready, or the battle is decided). */
  close(): void {
    this.lists.closeAll();
    this.abilityList.close();
    if (this.phase === 'target' && this.hero) this.host.look?.(this.hero, null, true);   // taken down under the cursor: as it stood
    this.host.targeting.clearTargetArrow();
    if (this.phase === 'notice') this.host.notice(null);
    this.title.visible = this.menu.visible = this.hint.visible = this.sideRow.visible = false;
    this.side = null;
    this.host.activeHero.hide();
    this.host.display.partyPanel.setActive(-1);
    this.host.display.updatePartySprites();
    this.phase = 'closed';
    this.hero = null;
  }

  private open(heroId: string): void {
    const { machine, config, display } = this.host;
    const index = Number(heroId.split('_')[1]);
    const actor = machine.allParty[index];
    this.hero = heroId;
    const sprite = display.partySprites[index];
    if (sprite) this.host.activeHero.show(sprite);
    display.partyPanel.setActive(index);
    this.title.text = actor.classData.mp ? `${actor.name} ${actor.mp}${actor.classData.mp.name ?? 'MP'}` : actor.name;
    this.title.visible = this.menu.visible = this.hint.visible = true;
    // abilities step A4: a class that casts nothing shows its ability where Magic stands, with the own turns left
    this.abilities = listedAbilities(machine, actor);
    if (this.abilities.length === 1) { const row = abilityLabel(machine, heroId, this.abilities[0]); this.menu.setItem(1, row.label, row.enabled); }
    else if (this.abilities.length > 1) this.menu.setItem(1, abilityVerb(machine, actor.classData.id), true);
    else this.menu.setItem(1, 'Magic', canOpenSpells(actor));
    this.menu.setItemEnabled(2, canOpenItems(config.inventory, (id) => (config.inventory?.getQuantity(id) ?? 0) - machine.freeItems(id), actor));
    this.menu.setIndex(0);
    this.guard = MENU_CONFIRM_GUARD;
    this.phase = 'command';
  }

  private choose(value: string): void {
    const id = this.hero;
    const actor = id ? this.host.machine.allParty[Number(id.split('_')[1])] : undefined;
    if (!id || !actor) return;
    if (value === 'fight') {
      this.menu.visible = false;
      this.aim(false, false, (targetId) => this.submit({ type: 'fight', actorId: id, targetId }), () => { this.menu.visible = true; this.phase = 'command'; });
    } else if (value === 'magic' && this.abilities.length === 1) this.useAbility(id, this.abilities[0], () => { this.menu.visible = true; this.phase = 'command'; });
    else if (value === 'magic' && this.abilities.length > 1) this.showAbilities(id);
    else if (value === 'magic') this.lists.showSpells(actor);
    else if (value === 'item') this.lists.showItems(actor);
    else if (value === 'run') this.submit({ type: 'run', actorId: id });
  }

  /** The ability list in place of the root rows; cancel returns to them. */
  private showAbilities(id: string): void {
    const back = (): void => { this.abilityList.close(); this.menu.visible = true; this.phase = 'command'; };
    this.menu.visible = false;
    this.abilityList.open(this.host.machine, id, this.abilities, (a) => {
      if (this.abilityList.list) this.abilityList.list.visible = false;
      this.useAbility(id, a, () => { if (this.abilityList.list) this.abilityList.list.visible = true; this.phase = 'ability_ui'; });
    }, back);
    this.phase = 'ability_ui';
  }

  private useAbility(id: string, ability: RemixAbility, onCancel: () => void): void {
    if (ability.choices) {   // step A5b: the ability's own list (Rounds); cancel returns to where it was opened from
      const actor = this.host.machine.allParty[Number(id.split('_')[1])], from = this.abilityList.isOpen;
      this.menu.visible = false;
      this.abilityList.openChoices(this.host.machine, id, actor, ability, (abilityChoice) => this.submit({ type: 'ability', actorId: id, abilityId: ability.id, abilityChoice }),
        () => { this.abilityList.close(); if (from) this.showAbilities(id); else onCancel(); });
      this.phase = 'ability_ui';
      return;
    }
    if (ability.target !== 'enemy') return this.submit({ type: 'ability', actorId: id, abilityId: ability.id });
    this.menu.visible = false;
    this.aim(false, false, (targetId) => this.submit({ type: 'ability', actorId: id, abilityId: ability.id, targetId }), onCancel);
  }

  /** The target cursor (the active hero's arrow hides while it is up, as in Classic). */
  private aim(isParty: boolean, revive: boolean, onConfirm: (targetId: string) => void, onCancel: () => void, initialId?: string): void {
    const hero = this.hero;
    const done = (f: () => void, chosen: string | null): void => {
      this.host.activeHero.setArrowVisible(true);
      if (hero) this.host.look?.(hero, chosen, true);   // chosen: it keeps facing its target; cancelled: it turns back
      f();
    };
    this.host.activeHero.setArrowVisible(false);
    if (this.host.targeting.enterFieldTargeting(isParty, revive, (id) => done(() => onConfirm(id), id), () => done(onCancel, null), initialId)) {
      this.phase = 'target';
      this.look();
    }
  }

  /** The hero choosing faces what its cursor is on (a two-sided field). */
  private look(): void {
    const id = this.host.targeting.targetId;
    if (this.phase === 'target' && this.hero && id) this.host.look?.(this.hero, id);
  }

  /** Show one side command in place of the list (confirm takes it; cancel or the other direction returns), or the list again. */
  private offer(side: SideCommand | null): void {
    this.side = side;
    this.menu.visible = side === null;
    this.sideRow.visible = side !== null;
    this.sideRow.text = side === 'row' ? '\u25b6 Row' : side === 'defend' ? '\u25b6 Defend' : '';
    this.phase = side ? 'side' : 'command';
    this.host.events.emit('cursorMove', {});
  }

  private submit(command: BattleCommand): void {
    const ok = this.host.machine.submit(command);
    this.close();
    if (!ok) console.warn('Remix battle: a command was refused', command.type, command.actorId);
  }

  /** Cancel at the root, or `select`: this hero goes to the end of the ready list; the next one's menu opens. */
  private defer(): void {
    if (this.hero) this.host.machine.defer(this.hero);
    this.close();
  }

  private showNotice(text: string): void {
    this.host.notice(text);
    this.noticeTimer = holdFrames(NOTICE_FRAMES);
    this.phase = 'notice';
  }
}
