/**
 * The off hand in the shop's "Equip it now?" and the Item menu's quick equip (the follow-up to task T2 of
 * docs/REMIX_ATTACK_OPEN_ISSUES.md 8): in Remix a two-weapon class with its main hand filled is asked "Which hand?",
 * and the hand chosen receives the weapon. One-handed classes and Classic keep the one-step prompt.
 */
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { RemixWorld, type RemixFiles } from '../../src/data/remix/RemixWorld.js';
import { EquipNowPrompt, bestTakerIndex, canTakeNow, offersEquipNow } from '../../src/scenes/shop/EquipNowPrompt.js';
import { HAND_BACK, bestHandIndex, handsFor } from '../../src/scenes/shop/equipHands.js';
import { compareEquip } from '../../src/scenes/shopComparison.js';
import { ItemMenuScene } from '../../src/scenes/ItemMenuScene.js';
import type { Game } from '../../src/core/Game.js';
import { loadRealRegistries, tapInput, visibleLabels } from '../helpers/realData.js';
import { stubPortraits } from '../helpers/portraitStub.js';

const read = <T>(path: string): T => parse(readFileSync(path, 'utf-8')) as T;
const files = (): RemixFiles => ({
  items: read('assets/data/remix/items.yaml'), access: read('assets/data/remix/access.yaml'),
  shops: read('assets/data/remix/shops.yaml'), treasure: read('assets/data/remix/treasure.yaml'),
  drops: read('assets/data/remix/drops.yaml'),
});
const hero = (cls: string, level = 30): Character => new Character({ name: cls.slice(0, 5).toUpperCase(), classData: ClassRegistry.getClass(cls)!, level });
const item = (id: string) => ItemRegistry.getItem(id)!;
const worn = (c: Character): Array<string | undefined> => [c.getEquipped('weapon')?.id, c.getEquipped('shield')?.id];

/** The shop's prompt for `id` (already in the bag, as after a purchase) over `party`. */
function prompt(id: string, party: Character[], copies = 1, bag: Record<string, number> = { [id]: copies }) {
  const inventory = new Inventory();
  for (const [k, n] of Object.entries(bag)) inventory.add(k, n);
  const input = tapInput();
  const onDone = vi.fn();
  const onEquipped = vi.fn();
  const p = new EquipNowPrompt({ item: item(id), copies, party, inventory, onDone, onEquipped });
  const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => p.update(input as never));
  const toRow = (row: number): void => {
    for (let i = 0; i < 10 && p.selectedIndex !== row; i++) tap('down');
    expect(p.selectedIndex).toBe(row);
  };
  return { p, tap, toRow, inventory, onDone, onEquipped };
}

beforeAll(async () => {
  await loadRealRegistries();
  RemixWorld.install(files());
});
afterEach(() => { RemixWorld.apply('classic'); });

describe('the hands a bought weapon can go to', () => {
  it('Remix: the four two-weapon classes get both hands once the main hand is filled, the main hand alone while it is empty', () => {
    RemixWorld.apply('remix');
    for (const [cls, main, second] of [['sky_captain', 'long_sword', 'flintlock'], ['blade_dancer', 'short_sword', 'long_sword'],
      ['barbarian', 'hand_axe', 'hammer'], ['berserker', 'hand_axe', 'hammer']]) {
      const c = hero(cls);
      expect(handsFor(c, item(second)), `${cls} bare`).toEqual(['weapon']);
      c.equip('weapon', item(main));
      expect(handsFor(c, item(second)), cls).toEqual(['weapon', 'shield']);
    }
  });

  it('a weapon outside the class\'s off-hand families, armour, a one-handed class and Classic keep the one slot', () => {
    const classic = hero('berserker');
    classic.equip('weapon', item('hand_axe'));
    expect(handsFor(classic, item('hammer'))).toEqual(['weapon']);
    RemixWorld.apply('remix');
    const sky = hero('sky_captain'), knight = hero('knight'), aero = hero('aeronaut');
    for (const c of [sky, knight, aero]) c.equip('weapon', item('long_sword'));
    expect(handsFor(sky, item('short_sword'))).toEqual(['weapon']);          // a sky captain's off hand is a pistol's
    expect(handsFor(knight, item('short_sword'))).toEqual(['weapon']);
    expect(handsFor(knight, item('wooden_shield'))).toEqual(['shield']);
    expect(handsFor(aero, item('short_sword'))).toEqual(['weapon']);     // the base class stays one-handed
    expect(handsFor(hero('white_mage'), item('long_sword'))).toEqual([]);
  });

  it('the same weapon already in one hand leaves the other; in both, nothing (it needs a copy per hand)', () => {
    RemixWorld.apply('remix');
    const dancer = hero('blade_dancer');
    dancer.equip('weapon', item('long_sword'));
    expect(handsFor(dancer, item('long_sword'))).toEqual(['shield']);
    expect(canTakeNow(dancer, item('long_sword'))).toBe(true);
    dancer.equip('shield', item('long_sword'));
    expect(handsFor(dancer, item('long_sword'))).toEqual([]);
    expect(offersEquipNow(item('long_sword'), [dancer])).toBe(false);
    // Classic: the weapon already worn is still "equipped"
    RemixWorld.apply('classic');
    const war = hero('warrior');
    war.equip('weapon', item('long_sword'));
    expect(canTakeNow(war, item('long_sword'))).toBe(false);
  });
});

describe('the shop\'s "Equip it now?" (Remix)', () => {
  it('a sky captain holding a sword is asked "Which hand?" for a pistol: a row per hand with its own comparison, then Back', () => {
    RemixWorld.apply('remix');
    const sky = hero('sky_captain');
    sky.equip('weapon', item('long_sword'));
    const { p, tap, toRow, onDone } = prompt('flintlock', [sky]);
    const main = compareEquip(sky, item('flintlock'), 'weapon'), off = compareEquip(sky, item('flintlock'), 'shield');
    expect(visibleLabels(p)).toContain('Equip it now?');
    toRow(0); tap('confirm');
    expect(visibleLabels(p)).toContain('Which hand?');
    expect(visibleLabels(p)).not.toContain('Equip it now?');
    const sign = (d: number): string => (d > 0 ? `+${d}` : `${d}`);
    expect(p.labels).toEqual([
      { label: `Main hand  ATK ${main.now}→${main.next}  ${sign(main.diff)}`, enabled: true },
      { label: `Off hand   ATK ${off.now}→${off.next}  ${sign(off.diff)}`, enabled: true },
      { label: HAND_BACK, enabled: true },
    ]);
    expect(onDone).not.toHaveBeenCalled();
    expect(worn(sky)).toEqual(['long_sword', undefined]);
  });

  it('the off hand receives it: the main weapon stays, the bag gives the copy and gets nothing back', () => {
    RemixWorld.apply('remix');
    const sky = hero('sky_captain');
    sky.equip('weapon', item('long_sword'));
    const { tap, toRow, inventory, onDone, onEquipped } = prompt('flintlock', [sky]);
    toRow(0); tap('confirm'); toRow(1); tap('confirm');
    expect(worn(sky)).toEqual(['long_sword', 'flintlock']);
    expect([inventory.has('flintlock'), inventory.has('long_sword')]).toEqual([false, false]);
    expect(onEquipped).toHaveBeenCalledWith(sky);
    expect(onDone).toHaveBeenCalledTimes(1);
  });

  it('the main hand receives it: the old weapon goes back to the bag, the off hand is untouched', () => {
    RemixWorld.apply('remix');
    for (const cls of ['barbarian', 'berserker']) {
      const c = hero(cls);
      c.equip('weapon', item('hand_axe'));
      const { tap, toRow, inventory, onDone } = prompt('hammer', [c]);
      toRow(0); tap('confirm'); toRow(0); tap('confirm');
      expect(worn(c), cls).toEqual(['hammer', undefined]);
      expect([inventory.has('hammer'), inventory.getQuantity('hand_axe')], cls).toEqual([false, 1]);
      expect(onDone, cls).toHaveBeenCalledTimes(1);
    }
  });

  it('Back and cancel return to the members without equipping; the prompt is still open', () => {
    RemixWorld.apply('remix');
    const dancer = hero('blade_dancer');
    expect(dancer.equip('weapon', item('short_sword'))).toBeNull();
    const { p, tap, toRow, onDone, inventory } = prompt('long_sword', [dancer, hero('white_mage')]);
    for (const back of ['confirm', 'cancel'] as const) {
      toRow(0); tap('confirm');
      expect(p.labels).toHaveLength(3);
      if (back === 'confirm') toRow(2);
      tap(back);
      expect(visibleLabels(p)).toContain('Equip it now?');
      expect(p.labels.map((r) => r.enabled)).toEqual([true, false, true]);
    }
    expect(onDone).not.toHaveBeenCalled();
    expect([worn(dancer), inventory.getQuantity('long_sword')]).toEqual([['short_sword', undefined], 1]);
  });

  it('the hand cursor: the main hand when it gains, else an empty off hand, else Back (mashing confirm never downgrades)', () => {
    RemixWorld.apply('remix');
    const barb = hero('barbarian');
    barb.equip('weapon', item('hand_axe'));
    const hands = handsFor(barb, item('hammer'));
    const better = compareEquip(barb, item('hammer'), 'weapon').diff > 0 ? ['hammer', 'hand_axe'] : ['hand_axe', 'hammer'];
    const strong = hero('barbarian'), weak = hero('barbarian');
    weak.equip('weapon', item(better[1]));
    strong.equip('weapon', item(better[0]));
    expect(bestHandIndex(weak, item(better[0]), hands)).toBe(0);
    expect(bestHandIndex(strong, item(better[1]), hands)).toBe(1);
    strong.equip('shield', item('flintlock'));
    expect(bestHandIndex(strong, item(better[1]), hands)).toBe(2);
    // the member cursor: the largest gain of each member's first open hand. Plan E13: the second weapon strikes, so
    // the strong one's off hand (its only open hand for a copy of its main weapon) gains too
    const gains = [compareEquip(strong, item(better[0]), 'shield').diff, compareEquip(weak, item(better[0]), 'weapon').diff];
    expect(gains.every((g) => g > 0)).toBe(true);
    expect(bestTakerIndex(item(better[0]), [strong, weak])).toBe(gains[0] >= gains[1] ? 0 : 1);
    expect(bestTakerIndex(item(better[1]), [strong])).toBe(1);
  });

  it('a second copy of the weapon in the main hand goes straight to the off hand; two bought copies fill both hands in turn', () => {
    RemixWorld.apply('remix');
    const dancer = hero('blade_dancer');
    expect(dancer.equip('weapon', item('short_sword'))).toBeNull();
    const { p, tap, toRow, inventory, onDone } = prompt('long_sword', [dancer], 2);
    toRow(0); tap('confirm'); toRow(0); tap('confirm');   // the main hand; the short sword returns to the bag
    expect(worn(dancer)).toEqual(['long_sword', undefined]);
    expect(onDone).not.toHaveBeenCalled();
    expect(p.labels[0].enabled).toBe(true);               // one copy left, and the off hand can take it
    toRow(0); tap('confirm');                             // one hand left: no hand step
    expect(worn(dancer)).toEqual(['long_sword', 'long_sword']);
    expect([inventory.has('long_sword'), inventory.getQuantity('short_sword')]).toEqual([false, 1]);
    expect(onDone).toHaveBeenCalledTimes(1);
  });

  it('a weapon in the off hand that replaces a piece there shows what is given up, and the piece returns to the bag', () => {
    RemixWorld.apply('remix');
    const dancer = hero('blade_dancer');
    expect(dancer.equip('weapon', item('short_sword'))).toBeNull();
    expect(dancer.equip('shield', item('war_fan'))).toBeNull();
    const { p, tap, toRow, inventory } = prompt('long_sword', [dancer]);
    toRow(0); tap('confirm');
    const off = compareEquip(dancer, item('long_sword'), 'shield');
    expect(off.defDiff).toBe(-item('war_fan').stats!.defense!);
    expect(compareEquip(dancer, item('long_sword'), 'weapon').defDiff).toBeUndefined();
    expect(off.diff).toBeGreaterThan(0);   // plan E13: the second sword strikes
    expect(p.labels[1].label).toBe(`Off hand   ATK ${off.now}→${off.next}  +${off.diff}  DEF ${off.defDiff}`);
    toRow(1); tap('confirm');
    expect(worn(dancer)).toEqual(['short_sword', 'long_sword']);
    expect(inventory.getQuantity('war_fan')).toBe(1);
  });

  it('one-handed classes and Classic see the one-step prompt: the pick equips the main hand at once', () => {
    for (const mode of ['classic', 'remix'] as const) {
      RemixWorld.apply(mode);
      const [cls, held] = mode === 'classic' ? ['berserker', 'hand_axe'] : ['knight', 'short_sword'];
      const c = hero(cls);
      expect(c.equip('weapon', item(held)), mode).toBeNull();
      const { p, tap, toRow, inventory, onDone } = prompt('long_sword', [c]);
      expect(p.labels.map((r) => r.label)).toEqual([expect.stringMatching(/^[A-Z]+ {2}ATK \d+→\d+ {2}[+-]?\d+$/), 'Not now']);
      toRow(0); tap('confirm');
      expect(worn(c), mode).toEqual(['long_sword', undefined]);
      expect(inventory.getQuantity(held), mode).toBe(1);
      expect(onDone, mode).toHaveBeenCalledTimes(1);
    }
  });
});

describe('the Item menu\'s quick equip (Remix)', () => {
  function openMenu(c: Character, items: Record<string, number>) {
    const input = tapInput();
    const party = new PartyManager();
    party.add(c);
    const inventory = new Inventory();
    for (const [id, n] of Object.entries(items)) inventory.add(id, n);
    const game = { input, party, inventory, scenes: { pop: vi.fn(), get: vi.fn() } };
    const menu = new ItemMenuScene(game as unknown as Game, stubPortraits());
    menu.enter();
    const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => menu.update(1));
    const toRow = (row: number): void => {
      for (let i = 0; i < 10 && menu.equipPrompt.selectedIndex !== row; i++) tap('down');
      expect(menu.equipPrompt.selectedIndex).toBe(row);
    };
    return { menu, tap, toRow, inventory };
  }

  it('a sky captain picks the off hand for a pistol from the bag; the result names the item', () => {
    RemixWorld.apply('remix');
    const sky = hero('sky_captain');
    sky.equip('weapon', item('long_sword'));
    const { menu, tap, toRow, inventory } = openMenu(sky, { flintlock: 1 });
    tap('confirm');
    expect(visibleLabels(menu.container)).toContain('Equip on whom?');
    toRow(0); tap('confirm');
    expect(visibleLabels(menu.container)).toContain('Which hand?');
    expect(menu.equipPrompt.rows.map((r) => r.label.split('  ')[0].trim())).toEqual(['Main hand', 'Off hand', 'Back']);
    toRow(1); tap('confirm');
    expect(worn(sky)).toEqual(['long_sword', 'flintlock']);
    expect(inventory.has('flintlock')).toBe(false);
    expect(menu.equipPrompt.rows).toEqual([]);
    expect(visibleLabels(menu.container)).toContain(`${sky.name} equipped Flintlock.`);
  });

  it('a berserker picks the main hand; Back returns to "Equip on whom?" and Cancel closes without a change', () => {
    RemixWorld.apply('remix');
    const ber = hero('berserker');
    ber.equip('weapon', item('hand_axe'));
    const { menu, tap, toRow, inventory } = openMenu(ber, { hammer: 1 });
    tap('confirm'); toRow(0); tap('confirm'); toRow(2); tap('confirm');
    expect(visibleLabels(menu.container)).toContain('Equip on whom?');
    expect(menu.equipPrompt.rows[menu.equipPrompt.rows.length - 1].label).toBe('Cancel');
    toRow(0); tap('confirm'); toRow(0); tap('confirm');
    expect(worn(ber)).toEqual(['hammer', undefined]);
    expect([inventory.has('hammer'), inventory.getQuantity('hand_axe')]).toEqual([false, 1]);
  });

  it('Classic: the same berserker gets no hand step', () => {
    const ber = hero('berserker');
    ber.equip('weapon', item('hand_axe'));
    const { menu, tap, toRow } = openMenu(ber, { hammer: 1 });
    tap('confirm'); toRow(0); tap('confirm');
    expect(worn(ber)).toEqual(['hammer', undefined]);
    expect(menu.equipPrompt.rows).toEqual([]);
  });
});
