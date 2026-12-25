/**
 * Music tranche 5 (docs/MUSIC_PLAN.md 10): the key-item fanfare. When the party receives a key item by any route (a
 * chest, an NPC's gift or trade, a cutscene's `give_item`), the field plays `keyitem` once; its own track waits while
 * the fanfare rings and comes back when it has rung out, under the dialog that is still open or on the next free
 * frame. An ordinary item plays nothing, and a bag seen for the first time (a new game, a load) is not a pickup.
 */
import { beforeAll, describe, expect, it, vi } from 'vitest';
import type { DataLoader } from '../../src/core/DataLoader.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { FieldMusic } from '../../src/scenes/exploration/fieldMusic.js';
import { KEY_ITEM_JINGLE, KEY_ITEM_JINGLE_MS, KeyItemWatch } from '../../src/scenes/exploration/keyItemWatch.js';
import { CutsceneManager } from '../../src/systems/CutsceneManager.js';
import type { MapNPC } from '../../src/types/index.js';
import { ITEMS } from '../helpers/balanceData.js';
import { npcHost } from '../helpers/npcActions.js';

const keyChest: MapNPC = { id: 'chest_lute', x: 2, y: 2, sprite: 'chest', dialog: [], chestItem: 'lute', chestFlag: 'CHEST_LUTE' };
const potionChest: MapNPC = { id: 'chest_potion', x: 3, y: 2, sprite: 'chest', dialog: [], chestItem: 'potion', chestFlag: 'CHEST_POTION' };
const giver: MapNPC = { id: 'princess', x: 4, y: 2, sprite: 'princess', dialog: ['Take this.'], giftItem: 'lute', giftFlag: 'GOT_LUTE' };
const trader: MapNPC = { id: 'apothecary', x: 5, y: 2, sprite: 'old_man', dialog: ['The herb! Take this key.'],
  requiredItem: 'herb', takeItem: true, giftItem: 'mystic_key', giftFlag: 'GOT_KEY' };

/** A field resolver on a hand-turned clock, with the town's track playing and the bag seen once. */
function field(bag: Inventory) {
  const clock = { ms: 1000 };
  const play = vi.fn().mockResolvedValue(undefined);
  const fm = new FieldMusic({ play, playOnce: (id) => play(id, false), now: () => clock.ms });
  const frame = (): void => { fm.tick(bag); fm.frame('cornelia', 'walking', 'town'); };   // a free field frame
  const dialogFrame = (): void => fm.tick(bag);                                            // a frame under a dialog
  frame();
  const plays = (): unknown[][] => play.mock.calls.slice(1);                               // after the town's first play
  return { fm, clock, play, frame, dialogFrame, plays };
}

beforeAll(async () => {
  ItemRegistry.reset();
  await ItemRegistry.init({ loadItems: async () => ITEMS } as Pick<DataLoader, 'loadItems'> as DataLoader);
});

describe('KeyItemWatch', () => {
  it('the test items: the lute and the mystic key are key items, a potion is not', () => {
    expect(ItemRegistry.getItem('lute')?.type).toBe('key');
    expect(ItemRegistry.getItem('mystic_key')?.type).toBe('key');
    expect(ItemRegistry.getItem('potion')?.type).not.toBe('key');
  });

  it('a new key item in the bag is noticed once; an ordinary item, a second look and a loss are not', () => {
    const bag = new Inventory();
    const watch = new KeyItemWatch();
    expect(watch.gained(bag)).toBe(false);
    bag.add('potion', 3);
    expect(watch.gained(bag)).toBe(false);
    bag.add('lute');
    expect(watch.gained(bag)).toBe(true);
    expect(watch.gained(bag)).toBe(false);
    bag.remove('lute');
    expect(watch.gained(bag)).toBe(false);
    bag.add('lute');
    expect(watch.gained(bag)).toBe(true);     // handed back and received again
  });

  it('the first look at a bag only notes it: a load with key items is not a pickup', () => {
    const watch = new KeyItemWatch();
    const saved = new Inventory();
    saved.add('lute');
    expect(watch.gained(saved)).toBe(false);
    const loaded = new Inventory();           // Game.restoreState replaces the bag
    loaded.add('lute');
    loaded.add('mystic_key');
    expect(watch.gained(loaded)).toBe(false);
    loaded.add('crown');
    expect(watch.gained(loaded)).toBe(true);
  });
});

describe('the key-item fanfare in the field', () => {
  it('a chest with a key item plays keyitem once; the town track waits, then comes back under the open dialog', () => {
    const h = npcHost([keyChest]);
    const f = field(h.game.inventory);
    expect(f.play).toHaveBeenLastCalledWith('town');
    expect(h.actions.talk(h.entity('chest_lute'))).toBe(true);
    expect(h.game.inventory.has('lute')).toBe(true);
    f.dialogFrame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false]]);
    // it rings: neither a frame under the dialog nor a free frame restarts anything
    f.clock.ms += KEY_ITEM_JINGLE_MS - 1;
    f.dialogFrame();
    f.frame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false]]);
    // rung out: the track it interrupted returns while the dialog is still open, once
    f.clock.ms += 1;
    f.dialogFrame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false], ['town']]);
    f.dialogFrame();
    f.frame();
    f.frame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false], ['town']]);
  });

  it('a dialog closed early: the fanfare is not cut, and the first free frame after it brings the field track back', () => {
    const h = npcHost([keyChest]);
    const f = field(h.game.inventory);
    h.actions.talk(h.entity('chest_lute'));
    f.frame();
    f.clock.ms += 500;
    f.frame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false]]);
    f.clock.ms += KEY_ITEM_JINGLE_MS;
    f.frame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false], ['town']]);
  });

  it('an NPC gift and a trade for a key item play it; an ordinary chest plays nothing', () => {
    const h = npcHost([giver, trader, potionChest]);
    h.game.inventory.add('herb');
    const f = field(h.game.inventory);
    h.actions.talk(h.entity('chest_potion'));
    f.dialogFrame();
    expect(h.game.inventory.has('potion')).toBe(true);
    expect(f.plays()).toEqual([]);
    h.actions.talk(h.entity('princess'));
    f.dialogFrame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false]]);
    f.clock.ms += KEY_ITEM_JINGLE_MS;
    f.frame();
    h.actions.talk(h.entity('apothecary'));
    expect(h.game.inventory.has('herb')).toBe(false);
    f.dialogFrame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false], ['town'], [KEY_ITEM_JINGLE, false]]);
  });

  it("a cutscene's give_item plays it, and the cutscene's own track returns after it", async () => {
    const bag = new Inventory();
    const f = field(bag);
    f.fm.override('opening');                     // the cutscene's music step
    await new CutsceneManager({ showDialog: vi.fn().mockResolvedValue(undefined), flags: new GameFlags(), party: [], inventory: bag })
      .play([{ type: 'give_item', item: 'lute', announce: true }]);
    f.dialogFrame();
    f.clock.ms += KEY_ITEM_JINGLE_MS;
    f.dialogFrame();
    expect(f.plays()).toEqual([['opening'], [KEY_ITEM_JINGLE, false], ['opening']]);
    f.frame();                                    // the cutscene is over: the field's track
    expect(f.plays().slice(-1)).toEqual([['town']]);
  });

  it('a key item granted while the field was paused (a guarded chest, at the end of its fight) plays on the resume', () => {
    const bag = new Inventory();
    const f = field(bag);
    bag.add('lute');                    // the battle is on top: the field takes no frame
    f.fm.reset();                       // ExplorationScene.onResume: the map's track again...
    f.fm.frame('cornelia', 'walking', 'town');
    f.dialogFrame();                    // ...and the first field frame sees the bag, under the found line
    expect(f.plays()).toEqual([['town'], [KEY_ITEM_JINGLE, false]]);
    f.clock.ms += KEY_ITEM_JINGLE_MS;
    f.dialogFrame();
    expect(f.plays()).toEqual([['town'], [KEY_ITEM_JINGLE, false], ['town']]);
  });

  it('a host that cannot play a one-shot (a test mock) plays no fanfare and holds nothing back', () => {
    const play = vi.fn().mockResolvedValue(undefined);
    const fm = new FieldMusic({ play });
    const bag = new Inventory();
    fm.tick(bag);
    bag.add('lute');
    fm.tick(bag);
    fm.frame('cornelia', 'walking', 'town');
    expect(play.mock.calls).toEqual([['town']]);
  });

  it('a reset while it rings (a question scene popped) does not cut it; a music step does', () => {
    const bag = new Inventory();
    const f = field(bag);
    bag.add('lute');
    f.dialogFrame();
    f.fm.reset();
    f.frame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false]]);
    f.fm.override('opening');
    f.clock.ms += KEY_ITEM_JINGLE_MS;
    f.dialogFrame();
    expect(f.plays()).toEqual([[KEY_ITEM_JINGLE, false], ['opening']]);
  });
});
