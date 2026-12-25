/**
 * The ability rows of the Remix command menu (docs/REMIX_ABILITIES_PLAN.md 7; steps A4a, A4b). A class that casts
 * nothing shows its ability where Magic stands; with two or more the row is the class's verb (`rules.battle.
 * abilityVerbs`, else "Skill") and opens their list in the command window. A passive ability has no row. A row the
 * hero cannot use now is grey and says why (`Break 2T`: its own turns left; `Burst -`: nothing to spend; `Focus 3/3`: the bank is full).
 * `take` runs the row once it is chosen: the list, an ability's own choices (step A5b), the target cursor, the command.
 */
import type { BattleCommand } from '../../../battle/BattleCommands.js';
import type { RemixBattleMachine } from '../../../battle/remix/RemixBattleMachine.js';
import type { Character } from '../../../entities/Character.js';
import type { EventBus } from '../../../core/EventBus.js';
import type { InputManager } from '../../../core/InputManager.js';
import type { RemixAbility } from '../../../types/remix.js';
import { Menu } from '../../../ui/Menu.js';
import type { Window } from '../../../ui/Window.js';

/** The abilities the hero's second row offers: none for a caster, and never a passive. */
export function listedAbilities(machine: RemixBattleMachine, actor: Character): RemixAbility[] {
  const casts = actor.classData.spellLevels.white + actor.classData.spellLevels.black > 0;   // a pool with no spells (Powder) is no caster
  return casts ? [] : machine.abilities.of(actor.classData.id).filter((a) => !a.passive);
}

/** A row's label and whether it can be taken now. */
export function abilityLabel(machine: RemixBattleMachine, heroId: string, ability: RemixAbility): { label: string; enabled: boolean } {
  const block = machine.abilityBlock(heroId, ability.id);
  const stacks = ability.effect === 'focus' ? machine.marks.focusStacks(heroId) : 0;
  const name = stacks > 0 ? `${ability.name} ${stacks}/${ability.stacks ?? 1}` : ability.name;
  return { label: block && block !== '-' ? `${name} ${block}` : block && !stacks ? `${name} -` : name, enabled: block === null };
}

/** The second row of a class with two or more abilities. */
export function abilityVerb(machine: RemixBattleMachine, classId: string): string {
  return machine.abilities.verb(classId);
}

/** A choice's row name where its id is too long for the row beside the cost. */
const CHOICE_NAMES: Record<string, string> = { lightning: 'Thunder' };

/** What the ability rows need of the command menu that shows them (remixMenus.ts). */
export interface AbilityFlowHost {
  machine: RemixBattleMachine;
  /** Show or hide the root rows. */
  rootVisible(on: boolean): void;
  setState(state: 'command' | 'ability_ui'): void;
  /** The target cursor on the enemies. */
  aimEnemy(onConfirm: (targetId: string) => void, onCancel: () => void): void;
  submit(command: BattleCommand): void;
}

export class AbilityMenu {
  private menu: Menu | null = null;

  constructor(private readonly window: Window, private readonly events: EventBus, private readonly x: number, private readonly y: number) {}

  get isOpen(): boolean { return this.menu !== null; }
  get list(): Menu | null { return this.menu; }

  open(machine: RemixBattleMachine, heroId: string, abilities: readonly RemixAbility[], onPick: (ability: RemixAbility) => void, onCancel: () => void): void {
    this.show(abilities.map((a) => ({ ...abilityLabel(machine, heroId, a), value: a.id })), (id) => { const a = abilities.find((x) => x.id === id); if (a) onPick(a); }, onCancel);
  }

  /** The list an ability offers (Rounds: its elements, the one loaded marked `*`), each row with the pool's cost. */
  openChoices(machine: RemixBattleMachine, heroId: string, actor: Character, ability: RemixAbility, onPick: (choice: string) => void, onCancel: () => void): void {
    const unit = actor.classData.mp?.name ?? 'MP', loaded = machine.abilities.roundOf(heroId);
    this.show((ability.choices ?? []).map((c) => ({ label: `${CHOICE_NAMES[c] ?? `${c[0].toUpperCase()}${c.slice(1, 7)}`}${c === loaded ? '*' : ''} ${ability.cost ?? 0}${unit}`, value: c, enabled: true })), onPick, onCancel);
  }

  private show(rows: Array<{ label: string; value: string; enabled: boolean }>, onPick: (value: string) => void, onCancel: () => void): void {
    this.close();
    this.menu = new Menu({ items: rows, x: this.x, y: this.y, eventBus: this.events, onSelect: (item) => onPick(item.value), onCancel });
    this.window.addChild(this.menu);
  }

  /** The hero took its ability row: one ability is the row itself; two or more open their list. */
  take(h: AbilityFlowHost, id: string, abilities: readonly RemixAbility[]): void {
    if (abilities.length === 1) this.use(h, id, abilities, abilities[0], () => { h.rootVisible(true); h.setState('command'); });
    else this.showList(h, id, abilities);
  }

  /** The ability list in place of the root rows; cancel returns to them. */
  private showList(h: AbilityFlowHost, id: string, abilities: readonly RemixAbility[]): void {
    const back = (): void => { this.close(); h.rootVisible(true); h.setState('command'); };
    h.rootVisible(false);
    this.open(h.machine, id, abilities, (a) => {
      if (this.menu) this.menu.visible = false;
      this.use(h, id, abilities, a, () => { if (this.menu) this.menu.visible = true; h.setState('ability_ui'); });
    }, back);
    h.setState('ability_ui');
  }

  private use(h: AbilityFlowHost, id: string, abilities: readonly RemixAbility[], ability: RemixAbility, onCancel: () => void): void {
    if (ability.choices) {   // step A5b: the ability's own list (Rounds); cancel returns to where it was opened from
      const actor = h.machine.allParty[Number(id.split('_')[1])], from = this.isOpen;
      h.rootVisible(false);
      this.openChoices(h.machine, id, actor, ability, (abilityChoice) => h.submit({ type: 'ability', actorId: id, abilityId: ability.id, abilityChoice }),
        () => { this.close(); if (from) this.showList(h, id, abilities); else onCancel(); });
      h.setState('ability_ui');
      return;
    }
    if (ability.target !== 'enemy') return h.submit({ type: 'ability', actorId: id, abilityId: ability.id });
    h.rootVisible(false);
    h.aimEnemy((targetId) => h.submit({ type: 'ability', actorId: id, abilityId: ability.id, targetId }), onCancel);
  }

  update(input: InputManager): void { this.menu?.update(input); }

  close(): void {
    if (!this.menu) return;
    this.window.removeChild(this.menu);
    this.menu.destroy({ children: true });
    this.menu = null;
  }
}
