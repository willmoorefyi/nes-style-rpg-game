/**
 * Pass RP, RP2 (docs/REMIX_PLACEMENT_PLAN.md 8, docs/REMIX_PLACEMENT_REVIEW.md): the Remix world at run time, on the real data: Classic is untouched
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
import { ModeSelectScene } from '../../src/scenes/ModeSelectScene.js';
import { BattleTrigger } from '../../src/systems/BattleTrigger.js';
import { dropLines, rollDrop } from '../../src/systems/remixDrops.js';
import { countedName, foundText } from '../../src/systems/pickupText.js';
import { sellItems } from '../../src/scenes/shop/shopLists.js';
import { slotLabel } from '../../src/scenes/save/slotView.js';
import { partyAttack } from '../../src/battle/CombatStats.js';
import { performUpgrade } from '../../src/systems/ClassUpgradeSystem.js';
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
const hero = (classId: string, level = 1) => new Character({ name: classId, classData: ClassRegistry.getClass(classId)!, level });
const item = (id: string) => ItemRegistry.getItem(id)!;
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
    const rapier = item('rapier');   // the classic object, read in Classic
    const beast = ClassRegistry.getClass('beastmaster');
    expect(RemixWorld.apply('remix')).toBe('remix');
    expect(item('bronze_sword').price).toBe(18);
    expect(ItemRegistry.getAllByType('weapon')).toHaveLength(130);   // pass RW: six more (harpoons, flasks)
    expect(item('rapier')).not.toBe(rapier);   // RP2 F1: Remix holds its own copy of a classic piece
    expect(item('rapier').ownClass).toBe(true);
    expect(rapier.ownClass).toBeUndefined();   // and the classic record is not touched
    expect(ClassRegistry.getClass('beastmaster')).not.toBe(beast);
    RemixWorld.apply('classic');
    expect(item('rapier')).toBe(rapier);
    expect(ClassRegistry.getClass('beastmaster')).toBe(beast);
    expect(ClassRegistry.getAllClasses().get('beastmaster')).toBe(beast);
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
    expect(remix.dialog).toEqual(['You found the Ragnarok!']);   // RP2 F6: a unique takes "the"
    expect(chest.chestItem).not.toBe('ragnarok');
    // RP2 F4: a unique on a floor with no consumable chest takes a gold chest, which becomes an item chest
    const gold = npcs('wnd-windworks-4').find((n) => n.chestFlag === 'CHEST_CS23_STAIR_HEAD')!;
    expect(gold.chestGold).toBeGreaterThan(0);
    const swapped = RemixWorld.npc(gold);
    expect(swapped.chestItem).toBe('gastraphetes');
    expect('chestGold' in swapped).toBe(false);
    expect(swapped.dialog).toEqual(['You found the Gastraphetes!']);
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
    expect(hero('warrior').canEquip(ItemRegistry.getItem('rapier')!)).toBe(true);   // RG 2: the warrior line's secondary
    expect(hero('jester').canEquip(ItemRegistry.getItem('storm_ring')!)).toBe(true);   // rings: everyone
  });

  it('the item card names the family and each line once', () => {
    RemixWorld.apply('remix');
    const card = itemDetailLines(ItemRegistry.getItem('javelin')!, gameLookups(), 60);
    expect(card.title).toBe('Javelin  Spear');
    expect(card.stats).toBe('ATK 9  HIT +15  CRIT 5');
    const abbr = (id: string) => ClassRegistry.getClass(id)!.abbr ?? ClassRegistry.getClass(id)!.name;
    const line = card.classes.join(' ');
    for (const id of ['shieldmaiden', 'diver', 'legionnaire', 'landsknecht', 'barbarian']) expect(line).toContain(abbr(id));
    expect(line.split(' ').slice(1)).toHaveLength(5);
    expect(itemDetailLines(ItemRegistry.getItem('storm_ring')!, gameLookups(), 60).classes).toEqual(['Classes: all']);
  });
});

describe('pass RP2 F1: the classic gear follows the Remix table (RG 2, 6.3, 6.3a)', () => {
  const can = (cls: string, id: string) => hero(cls).canEquip(item(id));

  it('by own class and family: the paladin holds a sword and the cleric does not; the jester holds no weapon', () => {
    RemixWorld.apply('remix');
    expect([can('paladin', 'mythril_sword'), can('cleric', 'mythril_sword')]).toEqual([true, false]);
    expect([can('cleric', 'chain_mail'), can('cleric', 'wooden_shield'), can('cleric', 'iron_helm')]).toEqual([true, true, true]);
    expect([can('tinker', 'hammer'), can('automaton', 'hammer'), can('automaton', 'chain_mail')]).toEqual([true, true, true]);
    expect([can('bard', 'mythril_sword'), can('white_wizard', 'thor_hammer')]).toEqual([false, false]);   // no longer by copy
    expect([can('red_mage', 'buckler'), can('red_mage', 'iron_shield')]).toEqual([true, false]);
    expect([can('barbarian', 'gloves'), can('barbarian', 'pro_ring'), can('barbarian', 'iron_helm')]).toEqual([false, true, true]);   // D-RG19
    expect([can('white_wizard', 'white_robe'), can('white_mage', 'white_robe'), can('black_wizard', 'white_robe')]).toEqual([true, false, false]);
    expect([can('warrior', 'excalibur'), can('knight', 'excalibur')]).toEqual([false, true]);   // knight-only in Classic: promoted only
    const masamune = ClassRegistry.getAll().filter((c) => can(c.id, 'masamune')).map((c) => c.id).sort();
    expect(masamune).toEqual(['barbarian', 'berserker', 'ninja', 'ronin', 'samurai']);
    for (const w of ItemRegistry.getAllByType('weapon')) expect(can('jester', w.id) || can('harlequin', w.id), w.id).toBe(false);
    expect(item('giant_sword').stats.attack).toBe(27);   // RG's retune
    // pass RP3: the top-end retunes, and the help line follows the numbers
    expect([item('masamune').stats.attack, item('masamune').hit, item('masamune').crit]).toEqual([50, 50, 100]);
    expect(item('masamune').description).toBe('The legendary blade. ATK 50, hit +50.');
    expect(item('light_axe').description).toBe('Use: HRM2. ATK 50.');
    expect(item('light_axe').hit).toBe(0);
    expect(item('giant_sword').description).toContain('ATK 27');
    expect(item('opal_armlet').stats.defense).toBe(22);
    expect(item('opal_armlet').description).toBe('An opal band. DEF 22, evade -1.');
    RemixWorld.apply('classic');
    expect(item('giant_sword').stats.attack).toBe(21);
    expect([item('masamune').stats.attack, item('masamune').crit, item('opal_armlet').stats.defense]).toEqual([56, 40, 34]);
    expect([can('cleric', 'chain_mail'), can('tinker', 'hammer')]).toEqual([false, false]);   // Classic: the copy rule, unchanged
  });

  it('every base class has a weapon at Remix Cornelia: its primary family, or RG 5.1\'s exceptions', () => {
    RemixWorld.apply('remix');
    const access = files().access;
    const primary: Record<string, string> = { warrior: 'sword', thief: 'knife', white_mage: 'staff', black_mage: 'staff', red_mage: 'sword',
      landsknecht: 'polearm', dark_fighter_hero: 'great_sword', legionnaire: 'sword', shieldmaiden: 'spear', diver: 'spear', hunter: 'bow',
      ronin: 'katana', arquebusier: 'musket', fencer: 'rapier', aeronaut: 'chakram', beastmaster: 'whip', tinker: 'hammer',
      witch_hunter: 'crossbow', dancer_hero: 'chakram', cleric: 'mace', clockmaker: 'hammer', shaman: 'staff', warlock: 'knife',
      gravity_adept: 'staff', rune_knight: 'sword', scholar_hero: 'staff', bard: 'rapier', apothecary: 'staff',
      monk: 'nunchaku', automaton: 'hammer', barbarian: 'hammer' };   // the last three: RG 5.1's stand-ins at S1
    const stock = ShopRegistry.getShop('cornelia_weapon')!.inventory.map(item);
    for (const line of Object.keys(access.lines)) {
      const mine = stock.filter((w) => hero(line).canEquip(w));
      if (line === 'jester') expect(mine).toHaveLength(0);
      else expect(mine.some((w) => w.family === primary[line]), `${line}: ${mine.map((w) => w.id).join(', ')}`).toBe(true);
    }
  });
});

describe('pass RP2 F2: only the monk and jester lines fight unarmed in Remix', () => {
  it('a beastmaster gains from her whip; bare hands of the monk line are 0.6 of the Classic number (step B2); a promoted copy keeps the Remix record', () => {
    const bare = partyAttack(hero('beastmaster', 14));
    const monk = partyAttack(hero('monk', 14));
    RemixWorld.apply('remix');
    const beast = hero('beastmaster', 14);
    const unarmed = partyAttack(beast);
    expect(unarmed).toBeLessThan(bare);   // no longer 2 x level
    expect(beast.equip('weapon', item('thorn_whip'))).not.toBe(false);
    expect(partyAttack(beast)).toBeGreaterThan(unarmed);
    expect(partyAttack(hero('monk', 14))).toBe(Math.floor(monk * 0.6));
    expect(ClassRegistry.getClass('jester')!.unarmedMartial).toBe(true);
    const up = hero('beastmaster', 14);
    expect(performUpgrade(up, ClassRegistry.getAllClasses())).toBe('Summoner');
    expect(up.classData.id).toBe('summoner');
    expect(up.classData.unarmedMartial).toBe(false);
  });
});

describe('pass RP2: the mode select applies the mode before the party creation reads the classes', () => {
  const choose = (row: 0 | 1) => {
    const game = { ...createMockGame(), nextGameMode: null as string | null };
    let pressed: string | null = null;
    game.input.isJustPressed.mockImplementation((k: string) => k === pressed);
    const scene = new ModeSelectScene(game as unknown as Game);
    scene.enter();
    for (const key of row === 1 ? ['down', 'confirm'] : ['confirm']) {
      pressed = key;
      scene.update(1);
    }
    return ClassRegistry.getAll().find((c) => c.id === 'beastmaster')!.unarmedMartial;
  };

  it('Remix after Classic gets the Remix records, Classic after Remix the classic ones (invariant)', () => {
    expect(choose(1)).toBe(false);
    expect(RemixWorld.mode).toBe('remix');
    expect(choose(0)).toBe(true);
    expect(RemixWorld.mode).toBe('classic');
    expect(choose(1)).toBe(false);
  });
});

describe('pass RP2 F6: what the player is told', () => {
  it('pickup and purchase lines; a help line for every placed item; a ring resists its element', () => {
    RemixWorld.apply('remix');
    expect(foundText('iron_knuckles')).toBe('You found Iron Knuckles!');
    expect(foundText('javelin')).toBe('You found a Javelin!');
    expect(countedName(item('leather_bracers'), 2)).toBe('2 Leather Bracers');
    expect(countedName(item('rowan_staff'), 2)).toBe('2 Rowan Staves');
    expect(item('javelin').description).toBe('Spear. ATK 9, hit +15, crit 5.');
    expect(item('ember_ring').description).toBe('Ring. DEF 4. Resists fire.');
    expect(item('buff_coat').description).toBe('Longcoat. DEF 15, evade -4.');
    const ringed = hero('thief');
    ringed.equip('hands', item('ember_ring'));
    expect(ringed.hasTempResist('fire')).toBe(true);
  });

  it('a unique is not for sale; a Remix save says so in its slot label', () => {
    RemixWorld.apply('remix');
    const bag = new Inventory();
    bag.add('ragnarok', 1);
    bag.add('javelin', 1);
    expect(sellItems(bag).map((r) => r.value)).toEqual(['javelin']);
    const party = new PartyManager();
    party.add(hero('shieldmaiden'));
    SaveManager.save(0, party, new Inventory(), new GameFlags(), 'cornelia', { x: 1, y: 1 }, 0, undefined, { gameMode: 'remix' });
    SaveManager.save(1, party, new Inventory(), new GameFlags(), 'cornelia', { x: 1, y: 1 }, 0, undefined, {});
    const [remix, classic] = SaveManager.getSaveSlots();
    expect(slotLabel(remix, 0)).toMatch(/  Remix$/);
    expect(slotLabel(classic, 1)).not.toContain('Remix');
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

  it('RP2: a worn piece its wearer may no longer equip goes to the bag on load; a Remix save is refused when Remix is not loaded', () => {
    const party = new PartyManager();
    const jester = hero('jester');
    jester.equip('weapon', item('wooden_nunchaku'));   // Classic lets the monk's copy hold it
    expect(jester.getEquipped('weapon')?.id).toBe('wooden_nunchaku');
    party.add(jester);
    SaveManager.save(0, party, new Inventory(), new GameFlags(), 'cornelia', { x: 1, y: 1 }, 0, undefined, { gameMode: 'remix' });
    const info = vi.spyOn(console, 'info').mockImplementation(() => {});
    const loaded = SaveManager.load(0)!;
    expect(loaded.party.all[0].getEquipped('weapon')).toBeNull();
    expect(loaded.inventory.getQuantity('wooden_nunchaku')).toBe(1);
    info.mockRestore();
    RemixWorld.apply('classic');
    RemixWorld.reset();
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    expect(SaveManager.load(0)).toBeNull();   // never loaded as Classic, which would drop its gear
    expect(RemixWorld.mode).toBe('classic');
    err.mockRestore();
    RemixWorld.install(files());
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
    expect(rollDrop(['goblin', 'goblin', 'ogre'], table, () => 0)).toEqual({ enemyId: 'goblin', item: 'short_bow' });
    const rolls = [0.5, 0];
    expect(rollDrop(['goblin', 'goblin', 'wolf', 'ogre'], table, () => rolls.shift()!)?.item).toBe('cudgel');
    expect(rolls).toHaveLength(0);   // two kinds listed: two rolls, none for the second goblin or the wolf
    expect(rollDrop(['goblin'], table, () => 1 / 32)).toBeNull();
    expect(rollDrop(['goblin'], table, () => 1 / 32 - 1e-9)?.item).toBe('short_bow');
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

  it('a won Remix battle with a forced roll puts the item in the bag and names the monster; Classic never drops; a full stack is left behind, and the line says so', async () => {
    const goblin = files().drops.drops.goblin;
    const remix = await fight('remix');
    expect(remix.inventory.add).toHaveBeenCalledWith(goblin);
    const [line] = dropLines('Goblin', goblin, true);
    expect(line).toMatch(/^The Goblin dropped an? .+!$/);
    expect(remix.events.emit).toHaveBeenCalledWith('showDialog', expect.objectContaining({ text: line }));
    const classic = await fight('classic');
    expect(classic.inventory.add).not.toHaveBeenCalled();
    const full = await fight('remix', false);
    expect(full.inventory.add).not.toHaveBeenCalled();
    expect(full.events.emit).toHaveBeenCalledWith('showDialog', expect.objectContaining({ text: dropLines('Goblin', goblin, false)[1] }));
    expect(dropLines('Goblin', goblin, false)[1]).toMatch(/^You can't carry another .+, so you leave it\.$/);
  });
});
