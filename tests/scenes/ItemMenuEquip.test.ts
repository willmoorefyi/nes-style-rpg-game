import { describe, it, expect, beforeAll, vi } from 'vitest';
import { ItemMenuScene } from '../../src/scenes/ItemMenuScene.js';
import { EQUIP_CANCEL, EQUIP_HELP } from '../../src/scenes/itemMenu/ItemMenuEquip.js';
import { CARD_LINE_STEP } from '../../src/ui/itemDetail/ItemDetailCard.js';
import { compareEquip } from '../../src/scenes/shopComparison.js';
import { signedDiff } from '../../src/scenes/shop/EquipNowPrompt.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import type { Game } from '../../src/core/Game.js';
import { loadRealRegistries, tapInput, visibleLabels } from '../helpers/realData.js';
import { stubPortraits } from '../helpers/portraitStub.js';

beforeAll(loadRealRegistries);

/** The Item menu for a party of `classes` ([name, class id]) holding `items`. */
function open(classes: Array<[string, string]>, items: Record<string, number>) {
  const input = tapInput();
  const party = new PartyManager();
  const members = classes.map(([name, cls]) => {
    const c = new Character({ name, classData: ClassRegistry.getClass(cls)! });
    party.add(c);
    return c;
  });
  const inventory = new Inventory();
  for (const [id, n] of Object.entries(items)) inventory.add(id, n);
  const game = { input, party, inventory, scenes: { pop: vi.fn(), get: vi.fn() } };
  const menu = new ItemMenuScene(game as unknown as Game, stubPortraits());
  const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => menu.update(1));
  /** Move the prompt's cursor to `row`. */
  const toRow = (row: number): void => {
    for (let i = 0; i < 10 && menu.equipPrompt.selectedIndex !== row; i++) tap('down');
    expect(menu.equipPrompt.selectedIndex).toBe(row);
  };
  return { menu, tap, toRow, members, inventory, game };
}

/** FGHTR (a Small Knife in hand) can equip the Rapier, W.MAG cannot, BARB is a copy class of the Warrior. */
function rapierParty() {
  expect(ClassRegistry.getClass('barbarian')!.copyOf).toBe('warrior');
  const ctx = open([['FGHTR', 'warrior'], ['W.MAG', 'white_mage'], ['BARB', 'barbarian']], { potion: 1, rapier: 2 });
  const [war, mage, barb] = ctx.members;
  expect(war.equip('weapon', ItemRegistry.getItem('small_knife')!)).not.toBe(false);
  ctx.menu.enter();
  return { ...ctx, war, mage, barb };
}

const rapier = () => ItemRegistry.getItem('rapier')!;
const snapshot = (inv: Inventory): string => JSON.stringify(inv.getAll());

describe('quick equip (2026-12-19): equipping a weapon or armour from the Item menu', () => {
  it('gear rows are enabled next to consumables; a key item stays greyed', () => {
    const key = ItemRegistry.getAllByType('key')[0].id;
    const { menu } = open([['FGHTR', 'warrior']], { potion: 1, rapier: 1, chain_mail: 1, [key]: 1 });
    menu.enter();
    expect(menu.itemRows.map((r) => r.enabled)).toEqual([true, true, true, false]);
  });

  it('the help bar on a gear row: the description, then "Confirm to equip."', () => {
    const { menu, tap } = rapierParty();
    expect(menu.helpText).toBe('Restores 30 HP to one ally.');
    tap('down');
    expect(EQUIP_HELP).toBe('Confirm to equip.');
    expect(menu.helpText).toBe(`${rapier().description} Confirm to equip.`);
    expect(menu.helpText).not.toContain('Equip menu');
  });

  it('confirm on a gear row opens "Equip on whom?": the change per member, "can\'t equip" greyed, Cancel last; the card stays', () => {
    const { menu, tap, war, barb } = rapierParty();
    expect(menu.equipPrompt.rows).toEqual([]);
    expect(menu.equipPrompt.rect).toBeNull();
    tap('down');
    const card = menu.cardLines.map((l) => l.text);
    tap('confirm');
    const row = (c: Character): string => {
      const cmp = compareEquip(c, rapier(), 'weapon');
      return `${c.name.padEnd(5)}  ATK ${cmp.now}→${cmp.next}  ${signedDiff(cmp.diff)}`;
    };
    expect(menu.equipPrompt.rows).toEqual([
      { label: row(war), enabled: true },
      { label: "W.MAG  can't equip", enabled: false },
      { label: row(barb), enabled: true },
      { label: EQUIP_CANCEL, enabled: true },
    ]);
    expect(EQUIP_CANCEL).toBe('Cancel');
    expect(menu.equipPrompt.rows[0].label).toMatch(/^FGHTR {2}ATK \d+→\d+ {2}\+\d+$/);
    const labels = visibleLabels(menu.container);
    expect(labels).toContain('Equip on whom?');
    expect(labels).not.toContain('Equip it now?');
    // the card, its picture and "Can equip" stay while the prompt is open
    expect(menu.cardLines.map((l) => l.text)).toEqual(card);
    expect(menu.cardImage).toBe('rapier');
    expect(menu.canEquipLine).toBe('Can equip: FGHTR, BARB');
    // the list does not move while the prompt has the cursor
    tap('down');
    expect(menu.selectedIndex).toBe(1);
  });

  it('choosing a member equips: the weapon changes, the bag changes both ways, the cursor stays, the result shows under the card', () => {
    const { menu, tap, toRow, war, barb, inventory } = rapierParty();
    tap('down');
    tap('confirm');
    toRow(0);
    tap('confirm'); // FGHTR
    expect(war.getEquipped('weapon')?.id).toBe('rapier');
    expect(barb.getEquipped('weapon')).toBeNull();
    expect(inventory.getQuantity('rapier')).toBe(1);
    expect(inventory.getQuantity('small_knife')).toBe(1);
    expect(menu.equipPrompt.rows).toEqual([]);
    expect(menu.equipPrompt.rect).toBeNull();
    expect(menu.selectedIndex).toBe(1);
    expect(menu.itemRows).toEqual([
      { label: 'Potion x1', enabled: true },
      { label: 'Rapier x1', enabled: true },
      { label: `${ItemRegistry.getItem('small_knife')!.name} x1`, enabled: true },
    ]);
    expect(menu.resultMessage).toBe('FGHTR equipped Rapier.');
    // still on the Rapier's card: the result is in view under it, clear of its lines
    expect(menu.cardLines[0].text).toContain('Rapier');
    expect(visibleLabels(menu.container)).toContain('FGHTR equipped Rapier.');
    tap('up'); // the Potion: the result stays, with the party rows
    expect(visibleLabels(menu.container)).toContain('FGHTR equipped Rapier.');
    expect(menu.partyLabels).toHaveLength(3);
    // the list has the cursor again: the second copy goes to the copy class, and the row leaves the list
    tap('down');
    tap('confirm');
    expect(menu.equipPrompt.rows[0]).toEqual({ label: 'FGHTR  equipped', enabled: false });
    toRow(2);
    tap('confirm'); // BARB
    expect(barb.getEquipped('weapon')?.id).toBe('rapier');
    expect(inventory.getQuantity('rapier')).toBe(0);
    expect(menu.resultMessage).toBe('BARB equipped Rapier.');
    expect(menu.itemRows.map((r) => r.label)).toEqual(['Potion x1', `${ItemRegistry.getItem('small_knife')!.name} x1`]);
    expect(menu.selectedIndex).toBe(1);
  });

  it('Cancel (the button, or the last row) returns to the list with nothing changed', () => {
    const { menu, tap, toRow, war, inventory } = rapierParty();
    const bag = snapshot(inventory);
    tap('down');
    for (const leave of [() => tap('cancel'), () => { toRow(3); tap('confirm'); }]) {
      tap('confirm');
      expect(menu.equipPrompt.rows).toHaveLength(4);
      leave();
      expect(menu.equipPrompt.rows).toEqual([]);
      expect(snapshot(inventory)).toBe(bag);
      expect(war.getEquipped('weapon')?.id).toBe('small_knife');
      expect(menu.resultMessage).toBe('');
      expect(menu.selectedIndex).toBe(1);
      expect(menu.cardLines[0].text).toContain('Rapier');
    }
    tap('up'); // the list has the cursor again
    expect(menu.selectedIndex).toBe(0);
  });

  it('nobody can equip it: the prompt still opens, every member greyed, the cursor on Cancel', () => {
    const { menu, tap, members, inventory } = open([['W.MAG', 'white_mage'], ['B.BELT', 'monk']], { rapier: 1 });
    menu.enter();
    tap('confirm');
    expect(menu.equipPrompt.rows).toEqual([
      { label: "W.MAG   can't equip", enabled: false },
      { label: "B.BELT  can't equip", enabled: false },
      { label: 'Cancel', enabled: true },
    ]);
    expect(menu.equipPrompt.selectedIndex).toBe(2);
    tap('confirm');
    expect(menu.equipPrompt.rows).toEqual([]);
    expect(inventory.getQuantity('rapier')).toBe(1);
    expect(members.every((c) => c.getEquipped('weapon') === null)).toBe(true);
  });

  it('a worn item the bag cannot take back (99 held): nothing changes and the refusal is the result', () => {
    const { menu, tap, toRow, war, inventory } = rapierParty();
    inventory.add('small_knife', 99);
    tap('down');
    tap('confirm');
    toRow(0);
    tap('confirm');
    expect(war.getEquipped('weapon')?.id).toBe('small_knife');
    expect(inventory.getQuantity('rapier')).toBe(2);
    expect(menu.resultMessage).not.toBe('');
    expect(menu.resultMessage).not.toContain('equipped');
    expect(visibleLabels(menu.container)).toContain(menu.resultMessage);
  });

  it('layout: for every weapon and armour (the tallest card included) the prompt is inside the party window, below the card', () => {
    const gear = [...ItemRegistry.getAllByType('weapon'), ...ItemRegistry.getAllByType('armor')];
    expect(gear.length).toBeGreaterThan(50);
    let tallest = 0;
    for (const item of gear) {
      // four members who can all equip it, so "Can equip" is as long as it gets
      const cls = item.usableBy?.[0] ?? 'warrior';
      const { menu, tap } = open([['AAAAAA', cls], ['BBBBBB', cls], ['CCCCCC', cls], ['DDDDDD', cls]], { [item.id]: 1 });
      menu.enter();
      tap('confirm');
      const rect = menu.equipPrompt.rect!;
      const win = menu.partyRect;
      expect(menu.equipPrompt.rows, item.id).toHaveLength(5);
      expect(rect.x >= win.x && rect.x + rect.width <= win.x + win.width, item.id).toBe(true);
      expect(rect.y >= win.y && rect.y + rect.height <= win.y + win.height, item.id).toBe(true);
      // bottom-aligned on the window's content
      expect(rect.y + rect.height, item.id).toBe(win.y + win.height - 24);
      // the card: its picture area, every text line and "Can equip" end above the prompt
      const cardTop = win.y + 24;
      const lineBottoms = menu.cardLines.map((l) => cardTop + l.y + CARD_LINE_STEP);
      expect(menu.cardBottom, item.id).toBeGreaterThan(Math.max(...lineBottoms));
      expect(menu.cardBottom, item.id).toBeLessThanOrEqual(rect.y);
      if (menu.cardImage) expect(cardTop + 220, item.id).toBeLessThanOrEqual(rect.y);
      tallest = Math.max(tallest, menu.cardBottom);
    }
    // the tallest card has a picture and at least four text lines over "Can equip"
    expect(tallest).toBeGreaterThanOrEqual(24 + 24 + 220 + 8 + 4 * CARD_LINE_STEP + 8 + CARD_LINE_STEP);
  });

  it('a consumable still asks who gets it and is used as before; no equip prompt opens', () => {
    const { menu, tap, war, inventory } = rapierParty();
    war.currentHp = 1;
    tap('confirm'); // the Potion
    expect(menu.equipPrompt.rows).toEqual([]);
    expect(menu.targetIndex).toBe(0);
    tap('confirm'); // on FGHTR
    expect(war.currentHp).toBeGreaterThan(1);
    expect(inventory.getQuantity('potion')).toBe(0);
    expect(menu.resultMessage).toContain('FGHTR recovers');
    expect(inventory.getQuantity('rapier')).toBe(2);
  });
});
