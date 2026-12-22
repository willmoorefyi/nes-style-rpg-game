/** BA-4 (docs/FIX_PLAN_PENINSULA.md T5a): battle leaves Tent and Cabin out of the Item list via `isUsable`. */
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { ItemSelectionUI } from '../../src/ui/ItemSelectionUI.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { ItemEffects } from '../../src/systems/ItemEffects.js';
import { Inventory } from '../../src/entities/Inventory.js';
import type { DataLoader } from '../../src/core/DataLoader.js';
import type { InputManager } from '../../src/core/InputManager.js';
import { createMockInput } from '../helpers/testUtils.js';

const items = [
  { id: 'potion', name: 'Potion', type: 'consumable' as const, stats: { hp: 30 }, price: 60, usableBy: [] },
  { id: 'tent', name: 'Tent', type: 'consumable' as const, stats: {}, price: 75, usableBy: [] },
  { id: 'cabin', name: 'Cabin', type: 'consumable' as const, stats: {}, price: 250, usableBy: [] },
];

const inBattle = (id: string) => !ItemEffects.isPartyItem(id);

function makeUI(inventory: Inventory, isUsable?: (id: string) => boolean) {
  return new ItemSelectionUI({
    inventory, partyMembers: [{ name: 'Hero', id: 'party_0' }], contentX: 0, contentY: 0,
    onSelect: vi.fn(), onCancel: vi.fn(), isUsable,
  });
}

describe('ItemSelectionUI isUsable (BA-4)', () => {
  beforeEach(async () => {
    ItemRegistry.reset();
    await ItemRegistry.init({ loadItems: async () => items } as Pick<DataLoader, 'loadItems'> as DataLoader);
  });

  it('{tent, potion} with the battle filter lists Potion only', () => {
    const inv = new Inventory();
    inv.add('tent');
    inv.add('potion', 3);
    const ui = makeUI(inv, inBattle);
    expect(ui.listedItemIds).toEqual(['potion']);
    expect(ui.hasNoItems()).toBe(false);
  });

  it('{tent} alone with the battle filter has no items', () => {
    const inv = new Inventory();
    inv.add('tent');
    inv.add('cabin');
    expect(makeUI(inv, inBattle).hasNoItems()).toBe(true);
  });

  it('with no filter every consumable is listed (field use)', () => {
    const inv = new Inventory();
    inv.add('tent');
    inv.add('potion');
    expect(makeUI(inv).listedItemIds).toEqual(['tent', 'potion']);
  });
});

describe('ItemSelectionUI quantityOf (B5)', () => {
  beforeEach(async () => {
    ItemRegistry.reset();
    await ItemRegistry.init({ loadItems: async () => items } as Pick<DataLoader, 'loadItems'> as DataLoader);
  });

  const labels = (ui: ItemSelectionUI): string[] => {
    const out: string[] = [];
    const walk = (c: { children: unknown[] }) => {
      for (const ch of c.children as Array<{ text?: unknown; children: unknown[] }>) {
        if (typeof ch.text === 'string') out.push(ch.text);
        walk(ch);
      }
    };
    walk(ui);
    return out;
  };

  it('drives the "x N" label: 3 Potions with 1 reserved read "Potion x2"', () => {
    const inv = new Inventory();
    inv.add('potion', 3);
    const ui = new ItemSelectionUI({
      inventory: inv, partyMembers: [], contentX: 0, contentY: 0, onSelect: vi.fn(), onCancel: vi.fn(),
      quantityOf: (id) => inv.getQuantity(id) - (id === 'potion' ? 1 : 0),
    });
    expect(labels(ui).some(t => t.includes('Potion x2'))).toBe(true);
    expect(labels(ui).some(t => t.includes('Potion x3'))).toBe(false);
  });

  it('an item at 0 is not listed; with nothing left the list is empty', () => {
    const inv = new Inventory();
    inv.add('potion', 1);
    const ui = new ItemSelectionUI({
      inventory: inv, partyMembers: [], contentX: 0, contentY: 0, onSelect: vi.fn(), onCancel: vi.fn(),
      quantityOf: () => 0,
    });
    expect(ui.listedItemIds).toEqual([]);
    expect(ui.hasNoItems()).toBe(true);
  });

  it('abilities step A3: a cooling row reads "Potion x3  7s", cannot be picked, counts down and opens again', () => {
    const inv = new Inventory();
    inv.add('potion', 3);
    let left = 6.2;
    const onNeedTarget = vi.fn();
    const ui = new ItemSelectionUI({
      inventory: inv, partyMembers: [], contentX: 0, contentY: 0, onSelect: vi.fn(), onCancel: vi.fn(), onNeedTarget,
      readyIn: () => left,
    });
    const input = createMockInput();
    const frame = (press?: 'confirm') => { if (press) input.press(press); ui.update(input as unknown as InputManager); input.clear(); };
    expect(labels(ui)).toContain('Potion x3  7s');
    frame('confirm');
    expect(onNeedTarget).not.toHaveBeenCalled();
    left = 2.9;
    frame();
    expect(labels(ui)).toContain('Potion x3  3s');
    left = 0;
    frame();
    expect(labels(ui)).toContain('Potion x3');
    frame('confirm');
    expect(onNeedTarget).toHaveBeenCalledWith('potion');
  });

  it('without `readyIn` (Classic) the rows are as they were', () => {
    const inv = new Inventory();
    inv.add('potion', 3);
    const ui = new ItemSelectionUI({ inventory: inv, partyMembers: [], contentX: 0, contentY: 0, onSelect: vi.fn(), onCancel: vi.fn() });
    expect(labels(ui).filter((t) => t.includes('Potion'))).toEqual(['Potion x3']);
  });
});
