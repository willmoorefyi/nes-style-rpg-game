/**
 * The ability rows of the Remix command menu (docs/REMIX_ABILITIES_PLAN.md 7; steps A4a, A4b). A class that casts
 * nothing shows its ability where Magic stands; with two or more the row is the class's verb (`rules.battle.
 * abilityVerbs`, else "Skill") and opens their list in the command window. A passive ability has no row. A row the
 * hero cannot use now is grey and says why (`Break 2T`: its own turns left; `Burst -`: nothing to spend; `Focus 3/3`: the bank is full).
 */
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

  update(input: InputManager): void { this.menu?.update(input); }

  close(): void {
    if (!this.menu) return;
    this.window.removeChild(this.menu);
    this.menu.destroy({ children: true });
    this.menu = null;
  }
}
