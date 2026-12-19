import { describe, it, expect, beforeAll, vi } from 'vitest';
import { ItemMenuScene, restPrompt } from '../../src/scenes/ItemMenuScene.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { ExplorationScene } from '../../src/scenes/ExplorationScene.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import type { Game } from '../../src/core/Game.js';
import type { MapData } from '../../src/types/index.js';
import { createMockGame, createMapData } from '../helpers/testUtils.js';
import { loadRealRegistries, tapInput, visibleLabels } from '../helpers/realData.js';
import { portraitMeta, stubPortraits, type StubOptions } from '../helpers/portraitStub.js';

beforeAll(loadRealRegistries);

/** The field item menu over a real exploration scene on `map`, with one hurt Warrior and a Tent. */
async function tentOn(map: MapData) {
  const base = createMockGame(map);
  const input = tapInput();
  const party = new PartyManager();
  const war = new Character({ name: 'WAR', classData: ClassRegistry.getClass('warrior')! });
  war.currentHp = 1;
  party.add(war);
  const inventory = new Inventory();
  inventory.add('tent', 1);
  const game = { ...base, input, party, inventory, scenes: { ...base.scenes, get: vi.fn() } };
  const exploration = new ExplorationScene(game as unknown as Game);
  await exploration.enter();
  game.scenes.get.mockImplementation((name: string) => (name === 'exploration' ? exploration : undefined));
  const menu = new ItemMenuScene(game as unknown as Game, stubPortraits());
  menu.enter();
  const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => menu.update(1));
  tap('confirm'); // the Tent (first and only item)
  return { war, inventory, menu, tap };
}

describe('MS-8: Tents and Cabins only where the map allows camping', () => {
  it('a town map (no camp) refuses the Tent and keeps it', async () => {
    const { war, inventory, menu } = await tentOn(createMapData({ id: 'town' }));
    expect(inventory.getQuantity('tent')).toBe(1);
    expect(war.currentHp).toBe(1);
    expect(visibleLabels(menu.container).join(' ')).toContain("You can't camp here.");
  });

  it('a map with camp: true lets the Tent heal (after Yes)', async () => {
    const { war, inventory, tap } = await tentOn(createMapData({ id: 'world', camp: true }));
    tap('confirm'); // Yes
    expect(inventory.getQuantity('tent')).toBe(0);
    expect(war.currentHp).toBeGreaterThan(1);
  });
});

describe('MS-7: the item menu shows descriptions and the targets\' HP and status', () => {
  function open(extra: Record<string, number> = {}) {
    const input = tapInput();
    const war = new Character({ name: 'FGHTR', classData: ClassRegistry.getClass('warrior')! });
    war.currentHp = 7;
    war.statusTracker.apply('poison', 99);
    const mage = new Character({ name: 'W.MAG', classData: ClassRegistry.getClass('white_mage')! });
    mage.currentHp = 0;
    const party = new PartyManager();
    party.add(war);
    party.add(mage);
    const inventory = new Inventory();
    inventory.add('potion', 2);
    inventory.add('antidote', 1);
    for (const [id, n] of Object.entries(extra)) inventory.add(id, n);
    const game = { input, party, inventory, scenes: { pop: vi.fn(), get: vi.fn() } };
    const menu = new ItemMenuScene(game as unknown as Game, stubPortraits());
    menu.enter();
    const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => menu.update(1));
    return { menu, tap, war, mage };
  }

  it('the help bar shows the highlighted item\'s description (not its name) and follows the cursor', () => {
    const { menu, tap } = open();
    expect(menu.helpText).toBe('Restores 30 HP to one ally.');
    expect(visibleLabels(menu.container)).toContain('Restores 30 HP to one ally.');
    tap('down');
    expect(menu.helpText).toBe('Cures poison on one ally.');
  });

  it('the target list shows each member\'s HP cur/max and status', () => {
    const { menu, tap, war, mage } = open();
    tap('confirm'); // Potion -> pick a target
    const labels = visibleLabels(menu.container);
    expect(labels.some((l) => l.startsWith('FGHTR') && l.includes(`HP   7/${String(war.maxHp).padStart(3)}`) && l.includes('POISON'))).toBe(true);
    expect(labels.some((l) => l.startsWith('W.MAG') && l.includes(`HP   0/${String(mage.maxHp).padStart(3)}`) && l.endsWith('KO'))).toBe(true);
  });

  it('the result of using an item stays on the result line', () => {
    const { menu, tap } = open();
    tap('confirm'); // Potion
    tap('confirm'); // on FGHTR
    expect(menu.resultMessage).toContain('FGHTR recovers');
  });

  it('pass ID: the result is hidden under a card and back when the cursor returns to a consumable', () => {
    const { menu, tap } = open({ rapier: 1 });
    tap('confirm'); // Potion
    tap('confirm'); // on FGHTR
    const shows = (): boolean => visibleLabels(menu.container).some((l) => l.includes('FGHTR recovers'));
    expect(shows()).toBe(true);
    tap('down'); // Antidote
    tap('down'); // Rapier: the card
    expect(menu.cardLines.length).toBeGreaterThan(0);
    expect(menu.resultMessage).toContain('FGHTR recovers');
    expect(shows()).toBe(false);
    tap('up');
    expect(shows()).toBe(true);
    tap('confirm'); // the Antidote is chosen: the old result clears
    expect(menu.resultMessage).toBe('');
  });
});

describe('E6: the rest prompt comes from the item data', () => {
  it('Tent and Cabin carry their prompt in items.yaml', () => {
    expect(ItemRegistry.getItem('tent')?.prompt).toBe('Rest in the Tent? (HP and charges restored by half)');
    expect(ItemRegistry.getItem('cabin')?.prompt).toBe('Rest in the Cabin? (HP and charges fully restored)');
    expect(restPrompt(ItemRegistry.getItem('cabin'), 'cabin')).toBe(ItemRegistry.getItem('cabin')?.prompt);
  });

  it('an item without a prompt falls back to "Use <name>?"', () => {
    expect(restPrompt({ name: 'Bedroll' }, 'bedroll')).toBe('Use Bedroll?');
    expect(restPrompt(undefined, 'bedroll')).toBe('Use bedroll?');
  });
});

describe('E6: the Tent asks first and shows what it did', () => {
  it('confirming the Tent opens a prompt and heals nobody yet', async () => {
    const { war, inventory, menu } = await tentOn(createMapData({ id: 'world', camp: true }));
    expect(menu.confirmPrompt).toContain('Rest in the Tent?');
    expect(menu.confirmPrompt).toContain('restored by half');
    expect(war.currentHp).toBe(1);
    expect(inventory.getQuantity('tent')).toBe(1);
  });

  it('No keeps the Tent', async () => {
    const { war, inventory, menu, tap } = await tentOn(createMapData({ id: 'world', camp: true }));
    tap('down');
    tap('confirm'); // No
    expect(menu.confirmPrompt).toBe('');
    expect(war.currentHp).toBe(1);
    expect(inventory.getQuantity('tent')).toBe(1);
  });

  it('Yes heals; the result stays across a cursor move and the party window shows the new HP', async () => {
    const { war, menu, tap } = await tentOn(createMapData({ id: 'world', camp: true }));
    tap('confirm'); // Yes
    expect(war.currentHp).toBeGreaterThan(1);
    expect(menu.resultMessage).toBe('The party rests in the tent.');
    tap('down');
    expect(menu.resultMessage).toBe('The party rests in the tent.');
    expect(menu.partyLabels[0]).toContain(`HP ${String(war.currentHp).padStart(3)}/`);
  });
});

describe('E7: the field item menu: two columns, the cursor keeps its place, gear can be chosen', () => {
  function open(items: Record<string, number>) {
    const input = tapInput();
    const war = new Character({ name: 'FGHTR', classData: ClassRegistry.getClass('warrior')! });
    war.currentHp = 3;
    const party = new PartyManager();
    party.add(war);
    const inventory = new Inventory();
    for (const [id, n] of Object.entries(items)) inventory.add(id, n);
    const game = { input, party, inventory, scenes: { pop: vi.fn(), get: vi.fn() } };
    const menu = new ItemMenuScene(game as unknown as Game, stubPortraits());
    menu.enter();
    const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => menu.update(1));
    return { menu, tap, war };
  }

  it('the list and the party window do not overlap; the party rows show on consumables and key items, the card on gear (pass ID)', () => {
    const { menu, war } = open({ potion: 2 });
    const a = menu.listRect;
    const b = menu.partyRect;
    expect(a.x + a.width <= b.x || b.x + b.width <= a.x).toBe(true);
    expect(menu.partyLabels).toHaveLength(1);
    expect(menu.partyLabels[0]).toContain(`HP   3/${String(war.maxHp).padStart(3)}`);
    expect(menu.cardLines).toEqual([]);
    const key = ItemRegistry.getAllByType('key')[0].id;
    const { menu: mixed, tap } = open({ potion: 1, [key]: 1, rapier: 1 });
    tap('down'); // the key item: still the party rows
    expect(mixed.partyLabels).toHaveLength(1);
    expect(mixed.cardLines).toEqual([]);
    tap('down'); // the Rapier: the card takes their place
    expect(mixed.partyLabels).toEqual([]);
    expect(mixed.cardLines[0].text).toBe('Rapier');
    expect(visibleLabels(mixed.container).some((l) => l.includes('HP   3/'))).toBe(false);
    tap('up');
    expect(mixed.partyLabels).toHaveLength(1);
    expect(visibleLabels(mixed.container).some((l) => l.includes('HP   3/'))).toBe(true);
  });

  it('after using the item on row 3 the cursor stays on row 3', () => {
    const { menu, tap } = open({ antidote: 1, tent: 1, potion: 3 });
    tap('down');
    tap('down');
    expect(menu.selectedIndex).toBe(2);
    tap('confirm'); // Potion
    tap('confirm'); // on FGHTR
    expect(menu.selectedIndex).toBe(2);
  });

  it('weapons can be chosen (quick equip, 2026-12-19), and their help says how', () => {
    const { menu, tap } = open({ potion: 1, rapier: 1 });
    expect(menu.itemRows.map((r) => r.enabled)).toEqual([true, true]);
    tap('down');
    // pass ID: the item's description first, then how to equip it (tests/scenes/ItemMenuEquip.test.ts has the flow)
    expect(menu.helpText).toBe(`${ItemRegistry.getItem('rapier')!.description} Confirm to equip.`);
  });
});

describe('U8: the item target cursor starts on who needs the item', () => {
  function open() {
    const input = tapInput();
    const party = new PartyManager();
    const make = (name: string, cls: string, hp?: number): Character => {
      const c = new Character({ name, classData: ClassRegistry.getClass(cls)! });
      if (hp !== undefined) c.currentHp = hp;
      party.add(c);
      return c;
    };
    make('FGHTR', 'warrior');
    const thief = make('THIEF', 'thief', 8);
    make('W.MAG', 'white_mage');
    make('B.MAG', 'black_mage', 0);
    const inventory = new Inventory();
    inventory.add('potion', 3);
    inventory.add('phoenix_down', 1);
    inventory.add('antidote', 1);
    const game = { input, party, inventory, scenes: { pop: vi.fn(), get: vi.fn() } };
    const menu = new ItemMenuScene(game as unknown as Game, stubPortraits());
    menu.enter();
    const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => menu.update(1));
    return { menu, tap, thief };
  }

  it('a Potion starts on the most hurt living member, a Phoenix Down on the fallen one', () => {
    const { menu, tap } = open();
    tap('confirm');                       // Potion
    expect(menu.targetIndex).toBe(1);     // THIEF at 8 HP
    tap('cancel');
    tap('down');
    tap('confirm');                       // Phoenix Down
    expect(menu.targetIndex).toBe(3);     // B.MAG at 0 HP
  });

  it('an Antidote starts on the first poisoned member, else on the first row', () => {
    const { menu, tap, thief } = open();
    tap('down');
    tap('down');
    tap('confirm');                       // Antidote, nobody poisoned
    expect(menu.targetIndex).toBe(0);
    tap('cancel');
    thief.statusTracker.apply('poison', 99);
    tap('confirm');
    expect(menu.targetIndex).toBe(1);
  });
});

describe('pass ID: the item card in the Item menu', () => {
  function open(classes: Array<[string, string]>, items: Record<string, number>, stub: StubOptions = {}, camp = false) {
    const input = tapInput();
    const party = new PartyManager();
    for (const [name, cls] of classes) party.add(new Character({ name, classData: ClassRegistry.getClass(cls)! }));
    const inventory = new Inventory();
    for (const [id, n] of Object.entries(items)) inventory.add(id, n);
    const game = { input, party, inventory, scenes: { pop: vi.fn(), get: vi.fn(() => ({ canCamp: () => camp })) } };
    const portraits = stubPortraits(stub);
    const menu = new ItemMenuScene(game as unknown as Game, portraits);
    menu.enter();
    const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => menu.update(1));
    return { menu, tap, portraits };
  }

  it('a weapon: its picture, the card text and who can equip it; a copy class is listed when its base class can', () => {
    expect(ClassRegistry.getClass('barbarian')!.copyOf).toBe('warrior');
    const { menu } = open([['FGHTR', 'warrior'], ['BARB', 'barbarian'], ['W.MAG', 'white_mage'], ['B.MAG', 'black_mage']], { iron_sword: 1 });
    expect(menu.cardImage).toBe('iron_sword');
    expect(menu.cardLines.map((l) => l.text)).toEqual(['Iron Sword  Sword', 'ATK 13  HIT +10  CRIT 10', 'Classes: WAR RDM KNT RDW']);
    expect(menu.canEquipLine).toBe('Can equip: FGHTR, BARB');
    expect(menu.partyLabels).toEqual([]);
    // the card and its last line fit the party window
    const bottom = Math.max(...menu.cardLines.map((l) => l.y)) + 2 * 32 + 8;
    expect(bottom).toBeLessThanOrEqual(menu.partyRect.height - 48);
  });

  it('armour the index lacks (a stub): a text card; nobody able reads "no one"', () => {
    const { menu, tap } = open([['W.MAG', 'white_mage']], { chain_mail: 1, potion: 1 }, { missing: ['chain_mail', 'potion'] });
    expect(menu.cardImage).toBeNull();
    expect(menu.cardLines.map((l) => l.text)).toEqual(['Chain Mail  Armor', 'DEF 15  EVADE -15', 'Classes: WAR RDM KNT NIN RDW']);
    expect(menu.canEquipLine).toBe('Can equip: no one');
    tap('down'); // the Potion: the party rows are back
    expect(menu.cardLines).toEqual([]);
    expect(menu.canEquipLine).toBe('');
    expect(menu.cardImage).toBeNull();
    expect(menu.partyLabels).toHaveLength(1);
    expect(menu.helpText).toBe('Restores 30 HP to one ally.');
    expect(menu.rowPicture).toBeNull();   // the stub index lacks the Potion
  });

  describe('pass IA (B3): the picture under the party rows on a consumable or key-item row', () => {
  const PARTY: Array<[string, string]> = [['FGHTR', 'warrior'], ['THIEF', 'thief'], ['W.MAG', 'white_mage'], ['B.MAG', 'black_mage']];
  // the committed pictures (every item has one); `missing` takes one out where a test needs an item without
  const potionH = portraitMeta().frames.potion.h;

  it('a consumable: the party rows stay and the picture is bottom-aligned in the party window, clear of the rows and the result line', () => {
    const { menu } = open(PARTY, { potion: 1 });
    expect(menu.partyLabels).toHaveLength(4);
    expect(menu.rowPicture).toBe('potion');
    expect(menu.cardImage).toBeNull();
    const r = menu.rowPictureRect!;
    const content = { x: 24 + 36, right: menu.partyRect.width - 24, bottom: menu.partyRect.height - 24 };
    expect(content.right - content.x).toBe(796);
    expect(r.y + r.height).toBe(content.bottom);
    expect(r.height).toBeLessThanOrEqual(220);
    expect(r.x >= content.x && r.x + r.width <= content.right).toBe(true);
    // the four party rows and the result line (row 6) end at y 24 + 6 * 36 = 240 of the window
    expect(r.y).toBeGreaterThanOrEqual(24 + 6 * 36);
    // the Potion (128 px tall) fills the 220 px area: between 1x and 2x, never shrunk
    expect(potionH).toBe(128);
    expect(r.height / potionH).toBeCloseTo(220 / potionH, 5);
  });

  it('the picture stays while a target is chosen and comes back with the list', () => {
    const { menu, tap } = open(PARTY, { potion: 2 });
    tap('confirm'); // the Potion: choose who
    expect(menu.targetIndex).toBeGreaterThanOrEqual(0);
    expect(menu.rowPicture).toBe('potion');
    tap('confirm'); // used
    expect(menu.resultMessage).not.toBe('');
    expect(menu.rowPicture).toBe('potion');
  });

  it('the picture stays while the Tent asks to confirm', () => {
    const { menu, tap } = open(PARTY, { tent: 1 }, {}, true);
    tap('confirm');
    expect(menu.confirmPrompt).not.toBe('');
    expect(menu.rowPicture).toBe('tent');
  });

  it('a key item shows its picture; a gear row shows the card (with its own picture) and no row picture; an item with no frame shows none', () => {
    const { menu, tap } = open(PARTY, { lute: 1, chain_mail: 1, antidote: 1 }, { missing: ['antidote'] });
    expect(menu.rowPicture).toBe('lute');
    expect(menu.partyLabels).toHaveLength(4);
    tap('down'); // the Chain Mail
    expect(menu.rowPicture).toBeNull();
    expect(menu.rowPictureRect).toBeNull();
    expect(menu.cardImage).toBe('chain_mail');
    expect(menu.cardLines[0].y).toBe(220 + 8);
    tap('down'); // the Antidote: not in this stub's index
    expect(menu.rowPicture).toBeNull();
    expect(menu.partyLabels).toHaveLength(4);
    tap('up');
    tap('up');
    expect(menu.rowPicture).toBe('lute');
  });

  it('the page loads only when a row needs it; an index that arrives late shows the picture on the open row', async () => {
    const { menu, portraits } = open(PARTY, { potion: 1 }, { loaded: false });
    expect(portraits.loads).toBe(1);
    expect(menu.rowPicture).toBeNull();
    await portraits.finish();
    expect(menu.rowPicture).toBe('potion');
    const late = open(PARTY, { potion: 1 }, { index: false });
    expect(late.menu.rowPicture).toBeNull();
    await late.portraits.finishIndex();
    expect(late.menu.rowPicture).toBe('potion');
  });
});
});
