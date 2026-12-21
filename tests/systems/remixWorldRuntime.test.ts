/**
 * Pass RP (docs/REMIX_PLACEMENT_PLAN.md 8): the Remix world at run time, on the real data: Classic is untouched
 * (isolation), `apply` swaps the overlays in and out, a chest and a keeper change through `RemixWorld.npc`, a Remix
 * item is equipped by its own classes only, the save keeps the mode, and a won battle may drop.
 */
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { loadRealRegistries } from '../helpers/realData.js';
import { createMockGame } from '../helpers/testUtils.js';
import { RemixWorld, type RemixFiles } from '../../src/data/remix/RemixWorld.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { ShopRegistry } from '../../src/data/ShopRegistry.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { Character } from '../../src/entities/Character.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { SaveManager } from '../../src/systems/SaveManager.js';
import { BattleTrigger } from '../../src/systems/BattleTrigger.js';
import { rollDrop } from '../../src/systems/remixDrops.js';
import { foundText } from '../../src/systems/pickupText.js';
import { gameLookups, itemDetailLines } from '../../src/ui/itemDetail/itemDetailLines.js';
import type { Game } from '../../src/core/Game.js';
import type { MapData, MapNPC } from '../../src/types/index.js';

const read = <T>(path: string): T => parse(readFileSync(path, 'utf-8')) as T;
const files = (): RemixFiles => ({
  items: read('assets/data/remix/items.yaml'), access: read('assets/data/remix/access.yaml'),
  shops: read('assets/data/remix/shops.yaml'), treasure: read('assets/data/remix/treasure.yaml'),
  drops: read('assets/data/remix/drops.yaml'),
});
const store = new Map<string, string>();
Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: {
  getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => { store.set(k, v); },
  removeItem: (k: string) => { store.delete(k); }, clear: () => store.clear(),
} });
const hero = (classId: string) => new Character({ name: classId, classData: ClassRegistry.getClass(classId)! });
const npcs = (map: string) => read<MapData>(`assets/maps/ai/${map}.yaml`).npcs;

beforeAll(async () => {
  await loadRealRegistries();
  RemixWorld.install(files());
});
afterEach(() => {
  RemixWorld.apply('classic');
  store.clear();
});

describe('pass RP: Classic is untouched and the overlays swap in and out', () => {
  const classicLooks = () => {
    expect(RemixWorld.mode).toBe('classic');
    expect(ItemRegistry.getItem('bronze_sword')).toBeUndefined();
    expect(ItemRegistry.getAllByType('weapon')).toHaveLength(43);
    expect(ShopRegistry.getShop('cornelia_weapon')!.inventory).toEqual(['wooden_nunchaku', 'small_knife', 'staff', 'rapier', 'hammer']);
    for (const id of ['dwarf_item', 'melmond_item', 'onrac_weapon', 'onrac_armor']) expect(ShopRegistry.getShop(id)!.closed).toBe(true);
    const chest = npcs('temple-of-fiends').find((n) => n.chestFlag === 'CHEST_TOF_POTION')!;
    expect(RemixWorld.npc(chest)).toBe(chest);   // the very object: nothing is rewritten in Classic
    expect(RemixWorld.drops).toBeNull();
  };

  it('classic mode reads the classic files only; remix then classic puts it back (invariant)', () => {
    classicLooks();
    expect(RemixWorld.apply('remix')).toBe('remix');
    expect(ItemRegistry.getItem('bronze_sword')?.price).toBe(35);
    expect(ItemRegistry.getAllByType('weapon')).toHaveLength(123);
    expect(ItemRegistry.getItem('rapier')?.ownClass).toBeUndefined();   // a classic item is the classic record
    RemixWorld.apply('classic');
    classicLooks();
  });

  it('Remix shops: Cornelia sells 16 weapons, the four closed shops open and their keepers greet', () => {
    RemixWorld.apply('remix');
    const shop = ShopRegistry.getShop('cornelia_weapon')!;
    expect(shop.inventory).toHaveLength(16);
    expect(shop.inventory).toContain('bronze_sword');
    for (const id of shop.inventory) expect(ItemRegistry.getItem(id), id).toBeDefined();
    for (const id of ['dwarf_item', 'melmond_item', 'onrac_weapon', 'onrac_armor']) expect(ShopRegistry.getShop(id)!.closed).toBeUndefined();
    expect(ShopRegistry.getShop('cornelia_white')!.inventory).toEqual(['cure', 'harm', 'fog', 'ruse']);   // no record: classic
    const keeper = npcs('onrac-weapon-shop').find((n) => n.shopId === 'onrac_weapon')!;
    expect(RemixWorld.npc(keeper).dialog).toEqual(ShopRegistry.getShop('onrac_weapon')!.greeting);
    expect(keeper.dialog).not.toEqual(RemixWorld.npc(keeper).dialog);   // the map's own NPC is not mutated
  });

  it('Remix chests: the overlay chest gives its item with its found line; other chests are the map\'s', () => {
    RemixWorld.apply('remix');
    const all = npcs('past-chaos');
    const chest = all.find((n) => n.chestFlag === 'CHEST_PST_SHRINE_WEST')!;
    const remix = RemixWorld.npc(chest);
    expect(remix).toMatchObject({ chestItem: 'ragnarok', chestFlag: 'CHEST_PST_SHRINE_WEST', x: chest.x, y: chest.y });
    expect(remix.dialog).toEqual([foundText('ragnarok')]);
    expect(remix.dialog[0]).toContain('Ragnarok');
    expect(chest.chestItem).not.toBe('ragnarok');
    const gear = npcs('sky-castle-3f').find((n) => n.chestFlag === 'CHEST_WND_D2_ADAMANT')!;
    expect(RemixWorld.npc(gear)).toBe(gear);
    const plain: MapNPC = { ...chest, chestFlag: 'CHEST_NOT_LISTED' };
    expect(RemixWorld.npc(plain)).toBe(plain);
  });
});

describe('pass RP: who equips a Remix item (D-RP12)', () => {
  it('by own class id: the spear goes to its lines, not to every copy of the warrior', () => {
    RemixWorld.apply('remix');
    const javelin = ItemRegistry.getItem('javelin')!;
    const kusarigama = ItemRegistry.getItem('kusarigama')!;
    expect(hero('shieldmaiden').canEquip(javelin)).toBe(true);
    expect(hero('valkyrie').canEquip(javelin)).toBe(true);
    expect(hero('barbarian').canEquip(javelin)).toBe(true);   // D-RG10
    expect(hero('warrior').canEquip(javelin)).toBe(false);
    expect(hero('hunter').canEquip(javelin)).toBe(false);
    expect(hero('thief').canEquip(kusarigama)).toBe(false);   // promoted only
    expect(hero('ninja').canEquip(kusarigama)).toBe(true);
    expect(hero('warrior').canEquip(ItemRegistry.getItem('rapier')!)).toBe(true);   // a classic item: the classic rule
    expect(hero('jester').canEquip(ItemRegistry.getItem('storm_ring')!)).toBe(true);   // rings: everyone
  });

  it('the item card names the family and each line once', () => {
    RemixWorld.apply('remix');
    const card = itemDetailLines(ItemRegistry.getItem('javelin')!, gameLookups(), 60);
    expect(card.title).toBe('Javelin  Spear');
    expect(card.stats).toBe('ATK 9  HIT +10  CRIT 5');
    const abbr = (id: string) => ClassRegistry.getClass(id)!.abbr ?? ClassRegistry.getClass(id)!.name;
    const line = card.classes.join(' ');
    for (const id of ['shieldmaiden', 'diver', 'legionnaire', 'landsknecht', 'barbarian']) expect(line).toContain(abbr(id));
    expect(line.split(' ').slice(1)).toHaveLength(5);
    expect(itemDetailLines(ItemRegistry.getItem('storm_ring')!, gameLookups(), 60).classes).toEqual(['Classes: all']);
  });
});

describe('pass RP: the save keeps the mode', () => {
  const save = (gameMode?: 'classic' | 'remix') => {
    const party = new PartyManager();
    const h = hero('shieldmaiden');
    if (gameMode === 'remix') h.equip('weapon', ItemRegistry.getItem('javelin')!);
    party.add(h);
    expect(SaveManager.save(0, party, new Inventory(), new GameFlags(), 'cornelia', { x: 1, y: 1 }, 0, undefined,
      gameMode ? { gameMode } : {})).toBe(true);
  };

  it('a Remix save loads as Remix with its Remix gear, even from Classic (the mode goes in before the party)', () => {
    RemixWorld.apply('remix');
    save('remix');
    RemixWorld.apply('classic');
    const loaded = SaveManager.load(0)!;
    expect(loaded.gameMode).toBe('remix');
    expect(RemixWorld.mode).toBe('remix');
    expect(loaded.party.all[0].getEquipped('weapon')?.id).toBe('javelin');
  });

  it('a save without the field is classic and writes no field; a load that fails puts the mode back', () => {
    save();
    expect(JSON.parse(store.get([...store.keys()][0])!).gameMode).toBeUndefined();
    RemixWorld.apply('remix');
    expect(SaveManager.load(0)!.gameMode).toBe('classic');
    expect(RemixWorld.mode).toBe('classic');
    RemixWorld.apply('remix');
    store.set([...store.keys()][0], '{not json');
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    expect(SaveManager.load(0)).toBeNull();
    expect(RemixWorld.mode).toBe('remix');
    err.mockRestore();
  });
});

describe('pass RP: monster drops', () => {
  const table = { chance: 32, drops: { goblin: 'short_bow', ogre: 'cudgel' } };

  it('rollDrop: one roll per listed kind in formation order, the first success wins, 1 in chance', () => {
    expect(rollDrop(['goblin', 'goblin', 'ogre'], table, () => 0)).toBe('short_bow');
    const rolls = [0.5, 0];
    expect(rollDrop(['goblin', 'goblin', 'wolf', 'ogre'], table, () => rolls.shift()!)).toBe('cudgel');
    expect(rolls).toHaveLength(0);   // two kinds listed: two rolls, none for the second goblin or the wolf
    expect(rollDrop(['goblin'], table, () => 1 / 32)).toBeNull();
    expect(rollDrop(['goblin'], table, () => 1 / 32 - 1e-9)).toBe('short_bow');
    expect(rollDrop(['wolf'], table, () => 0)).toBeNull();
    expect(rollDrop(['goblin'], null, () => 0)).toBeNull();
  });

  const fight = async (mode: 'classic' | 'remix', canAdd = true) => {
    RemixWorld.apply(mode);
    const base = createMockGame();
    const game = { ...base, party: { ...base.party, all: [{ name: 'Hero', level: 1, currentHp: 10, maxHp: 10, stats: {} }] },
      inventory: { canAdd: vi.fn(() => canAdd), add: vi.fn() } };
    game.data.loadEnemies.mockResolvedValue(read('assets/data/enemies.yaml'));
    const trigger = new BattleTrigger(game as unknown as Game, { ensure: async () => {} } as never, () => 0);
    await trigger.triggerBattle(['goblin', 'goblin']).catch(() => {});   // the scene push is mocked; the ids are kept
    trigger.onBattleEnd({ victory: true, xpReward: 1, goldReward: 1 });
    return game;
  };

  it('a won Remix battle with a forced roll puts the item in the bag and says so; Classic never drops; a full bag loses it', async () => {
    const remix = await fight('remix');
    expect(remix.inventory.add).toHaveBeenCalledWith('short_bow');
    expect(remix.events.emit).toHaveBeenCalledWith('showDialog', expect.objectContaining({ text: foundText('short_bow') }));
    const classic = await fight('classic');
    expect(classic.inventory.add).not.toHaveBeenCalled();
    const full = await fight('remix', false);
    expect(full.inventory.add).not.toHaveBeenCalled();
  });
});
