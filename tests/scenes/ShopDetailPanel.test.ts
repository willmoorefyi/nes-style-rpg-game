import { describe, it, expect, beforeAll, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { Game } from '../../src/core/Game.js';
import { LINE_HEIGHT, WINDOW_PADDING } from '../../src/core/LayoutConstants.js';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { ShopScene } from '../../src/scenes/ShopScene.js';
import { ShopDetailPanel, DETAIL_RECT } from '../../src/scenes/shop/ShopDetailPanel.js';
import { allTexts, loadRealRegistries, tapInput } from '../helpers/realData.js';
import { stubPortraits } from '../helpers/portraitStub.js';

beforeAll(loadRealRegistries);

function open(shopId: string, inv: Record<string, number> = {}) {
  const input = tapInput();
  const all = ['warrior', 'thief', 'white_mage', 'black_mage'].map((cls, i) => new Character({ name: `M${i}`, classData: ClassRegistry.getClass(cls)! }));
  const inventory = new Inventory();
  for (const [id, n] of Object.entries(inv)) inventory.add(id, n);
  const game = { input, inventory, party: { all, gold: 10000, addGold: vi.fn(), spendGold: vi.fn(() => true) }, events: { emit: vi.fn() }, scenes: { pop: vi.fn() } };
  const scene = new ShopScene(game as unknown as Game, shopId, stubPortraits());
  scene.enter();
  const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => scene.update(1));
  return { scene, tap };
}

describe('T6f: the help bar shows item descriptions; the detail panel does not repeat them', () => {
  it('the equipment shop describes the highlighted item once, in the help bar', () => {
    const { scene, tap } = open('cornelia_weapon');
    tap('confirm'); // Buy: the Wooden Nunchaku
    const first = ItemRegistry.getItem('wooden_nunchaku')!;
    // nobody in this party is a Monk, so the help warns first (E5)
    expect(scene.helpText).toBe(`No one in your party can equip this. ${first.description}`);
    expect(scene.detailLines).toHaveLength(4); // one line per member (pass ID: the item itself is on the card)
    tap('down'); // Small Knife
    expect(scene.cardLines[0].text.startsWith('Small Knife')).toBe(true);
    expect(scene.helpText).toBe(ItemRegistry.getItem('small_knife')!.description);
    const shown = allTexts(scene.container).map((t) => t.text.replace(/\n/g, ' '));
    expect(shown.filter((t) => t === ItemRegistry.getItem('small_knife')!.description)).toHaveLength(1);
  });

  it('the panel holds only the card and the comparison lines, never a description', () => {
    const panel = new ShopDetailPanel(stubPortraits());
    const all = ['warrior', 'thief', 'white_mage', 'black_mage'].map((cls) => new Character({ name: 'FGHTR2', classData: ClassRegistry.getClass(cls)! }));
    for (const item of ItemRegistry.getAllByType('weapon').concat(ItemRegistry.getAllByType('armor'))) {
      panel.show(item, all);
      const texts = allTexts(panel.window).map((t) => t.text).filter((t) => t !== '');
      expect(texts).toEqual([...panel.cardLines, ...panel.lines].map((l) => l.text));
      if (item.description) expect(texts.some((t) => t.replace(/\n/g, ' ').includes(item.description!))).toBe(false);
      const last = panel.lines[panel.lines.length - 1];
      expect(last.y + LINE_HEIGHT).toBeLessThanOrEqual(DETAIL_RECT.height - WINDOW_PADDING);
    }
  });

  it('an item shop has no panel while buying, but the help bar describes the item; it hides with the list', () => {
    const { scene, tap } = open('cornelia_item');
    expect(scene.helpText).toBe('');
    tap('confirm'); // Buy: Potion
    expect(scene.detailVisible).toBe(false);
    expect(scene.helpText).toBe('Restores 30 HP to one ally.');
    tap('cancel');
    expect(scene.helpText).toBe('');
  });

  it('selling also shows the description', () => {
    const { scene, tap } = open('cornelia_item', { antidote: 1 });
    tap('down'); // Sell
    tap('confirm');
    expect(scene.helpText).toBe(ItemRegistry.getItem('antidote')!.description);
  });

  it('the item list ends above the help bar (y 900)', () => {
    const { scene, tap } = open('cornelia_item');
    tap('confirm');
    const r = scene.itemWindowRect;
    expect(r.y + r.height).toBeLessThanOrEqual(900);
  });

  it('ShopScene.ts and its parts are each under 250 lines', () => {
    const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../src/scenes');
    for (const f of ['ShopScene.ts', 'shop/ShopDetailPanel.ts', 'shop/shopLists.ts', 'shop/spellLearners.ts', 'MagicShopScene.ts', 'EquipScene.ts',
      // pass ID: the item menu and the item card's files
      'ItemMenuScene.ts', 'itemMenu/ItemMenuCard.ts', '../ui/itemDetail/ItemDetailCard.ts', '../ui/itemDetail/itemDetailLines.ts',
      '../ui/itemDetail/portraitScale.ts', '../rendering/WeaponPortraits.ts', '../data/ItemDetailLabels.ts']) {
      const lines = (readFileSync(resolve(root, f), 'utf-8').match(/\n/g) ?? []).length; // as `wc -l`
      expect(lines, f).toBeLessThan(250);
    }
  });
});

describe('pass ID: the item card in the shop panel', () => {
  it('buying in an equipment shop: the weapon\'s picture and card above the four comparison rows', () => {
    const { scene, tap } = open('cornelia_weapon');
    tap('confirm'); // Buy: the Wooden Nunchaku
    expect(scene.detailVisible).toBe(true);
    expect(scene.cardImage).toBe('wooden_nunchaku');
    expect(scene.cardLines.map((l) => l.text)).toEqual(['Wooden Nunchaku  Nunchaku', 'ATK 12  HIT +0  CRIT 1', 'Classes: MNK NIN MST']);
    expect(scene.detailLines.map((l) => l.text)).toEqual(['M0  n/a', 'M1  n/a', 'M2  n/a', 'M3  n/a']);
  });

  it('selling with gear in the bag shows the panel in any shop, with the comparison rows; a potion row shows a text card only', () => {
    const { scene, tap } = open('cornelia_item', { rapier: 1, potion: 2 });
    tap('down'); // Sell
    tap('confirm');
    expect(scene.detailVisible).toBe(true);
    const width = scene.itemWindowRect.width;
    expect(scene.itemWindowRect.x + width).toBeLessThanOrEqual(scene.detailWindowRect.x);
    expect(scene.cardImage).toBe('rapier');
    expect(scene.cardLines[0].text).toBe('Rapier');
    expect(scene.detailLines).toHaveLength(4);
    expect(scene.detailLines[0].text).toMatch(/^M0 {2}ATK /);
    tap('down'); // the Potion
    expect(scene.cardLines.map((l) => l.text)).toEqual(['Potion  Item']);
    expect(scene.cardImage).toBeNull();
    expect(scene.detailLines).toEqual([]);
    expect(scene.helpText).toBe('Restores 30 HP to one ally.');
    expect(scene.itemWindowRect.width).toBe(width); // one width for as long as the list is open
  });

  it('selling with no gear in the bag: no panel', () => {
    const { scene, tap } = open('cornelia_weapon', { potion: 2 });
    tap('down'); // Sell
    tap('confirm');
    expect(scene.detailVisible).toBe(false);
    expect(scene.cardLines).toEqual([]);
  });

  it('selling the last piece of gear keeps the panel (text cards); an emptied list leaves it empty', () => {
    const { scene, tap } = open('cornelia_item', { rapier: 1, potion: 1 });
    tap('down'); // Sell
    tap('confirm');
    tap('confirm'); // the Rapier
    tap('confirm'); // x1
    expect(scene.itemLabels.some((l) => l.startsWith('Rapier'))).toBe(false);
    expect(scene.detailVisible).toBe(true);
    expect(scene.cardLines.map((l) => l.text)).toEqual(['Potion  Item']);
    tap('confirm'); // the Potion
    tap('confirm'); // x1
    expect(scene.itemLabels).toEqual(['(Nothing)']);
    expect(scene.detailVisible).toBe(true);
    expect(scene.cardLines).toEqual([]);
    expect(scene.detailLines).toEqual([]);
    // closing and reopening the list decides again: nothing to sell, no panel
    tap('cancel');
    tap('confirm');
    expect(scene.detailVisible).toBe(false);
  });

  it('the worst cases fit the panel: the picture, the card text and the party rows never overlap', () => {
    const panel = new ShopDetailPanel(stubPortraits());
    const all = ['warrior', 'thief', 'white_mage', 'black_mage'].map((cls) => new Character({ name: 'FGHTR2', classData: ClassRegistry.getClass(cls)! }));
    const bottom = DETAIL_RECT.height - WINDOW_PADDING;
    for (const id of ['flame_sword', 'staff', 'white_robe', 'ribbon', 'mage_staff', 'mythril_hammer']) {
      panel.show(ItemRegistry.getItem(id)!, all);
      const img = panel.cardImageRect;
      const card = panel.cardLines;
      const rows = panel.lines;
      expect(rows, id).toHaveLength(4);
      if (ItemRegistry.getItem(id)!.type === 'weapon') {
        expect(img, id).not.toBeNull();
        expect(img!.x, id).toBeGreaterThanOrEqual(WINDOW_PADDING);
        expect(img!.x + img!.width, id).toBeLessThanOrEqual(DETAIL_RECT.width - WINDOW_PADDING + 0.5);
        expect(img!.y, id).toBeGreaterThanOrEqual(WINDOW_PADDING);
        expect(img!.y + img!.height, id).toBeLessThanOrEqual(card[0].y);
      } else {
        expect(img, id).toBeNull();
      }
      const ys = [...card, ...rows].map((l) => l.y);
      for (let i = 1; i < ys.length; i++) expect(ys[i] - ys[i - 1], `${id} line ${i}`).toBeGreaterThanOrEqual(LINE_HEIGHT);
      expect(ys[ys.length - 1] + LINE_HEIGHT, id).toBeLessThanOrEqual(bottom);
    }
    // the Staff is the one weapon with two classes lines at this width
    panel.show(ItemRegistry.getItem('staff')!, all);
    expect(panel.cardLines).toHaveLength(4);
  });
});
