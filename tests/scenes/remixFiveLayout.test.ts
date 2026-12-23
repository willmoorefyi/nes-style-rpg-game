/**
 * Pass RE1 (docs/REMIX_ENGINE_PLAN.md 2.2): the shop's detail panel with a party of five. Every piece of gear of the
 * Remix world keeps its five member lines inside the panel, in order and readable; four members keep the full step.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { WINDOW_PADDING } from '../../src/core/LayoutConstants.js';
import { Character } from '../../src/entities/Character.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { RemixWorld, type RemixFiles } from '../../src/data/remix/RemixWorld.js';
import { ShopDetailPanel, DETAIL_RECT } from '../../src/scenes/shop/ShopDetailPanel.js';
import { CARD_LINE_STEP } from '../../src/ui/itemDetail/ItemDetailCard.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { stubPortraits } from '../helpers/portraitStub.js';

const read = <T>(path: string): T => parse(readFileSync(path, 'utf-8')) as T;
/** The closest five lines may sit (measured: the tallest card leaves this step). */
const MIN_STEP = 24;

beforeAll(async () => {
  await loadRealRegistries();
  RemixWorld.install({
    items: read('assets/data/remix/items.yaml'), access: read('assets/data/remix/access.yaml'),
    shops: read('assets/data/remix/shops.yaml'), treasure: read('assets/data/remix/treasure.yaml'),
    drops: read('assets/data/remix/drops.yaml'),
  } as RemixFiles);
  RemixWorld.apply('remix');
});
afterAll(() => { RemixWorld.apply('classic'); });

const party = (ids: string[]): Character[] => ids.map((cls) => new Character({ name: 'FGHTR2', classData: ClassRegistry.getClass(cls)! }));

describe('pass RE1: the shop card with five members', () => {
  it('every piece of gear: five member lines inside the panel, at least 24 px apart (measured worst 27, on the Flame Sword card)', () => {
    const panel = new ShopDetailPanel(stubPortraits());
    const five = party(['warrior', 'barbarian', 'arquebusier', 'hunter', 'white_mage']);
    const bottom = DETAIL_RECT.height - WINDOW_PADDING;
    let worst = CARD_LINE_STEP, worstId = '', gear = 0;
    for (const item of [...ItemRegistry.getAllByType('weapon'), ...ItemRegistry.getAllByType('armor')]) {
      gear++;
      panel.show(item, five);
      const rows = panel.lines;
      expect(rows, item.id).toHaveLength(5);
      const last = panel.cardLines[panel.cardLines.length - 1];
      expect(rows[0].y, item.id).toBeGreaterThan(last.y);
      const step = rows[1].y - rows[0].y;
      expect(step, item.id).toBeGreaterThanOrEqual(MIN_STEP);
      expect(rows[4].y + step, item.id).toBeLessThanOrEqual(bottom);
      if (step < worst) { worst = step; worstId = item.id; }
    }
    expect(gear).toBeGreaterThan(200);
    expect({ worst, worstId }).toEqual({ worst: 27, worstId: 'flame_sword' });
  });

  it('four members keep the full step on the same cards (invariant)', () => {
    const panel = new ShopDetailPanel(stubPortraits());
    panel.show(ItemRegistry.getItem('labrys')!, party(['warrior', 'thief', 'white_mage', 'black_mage']));
    expect(panel.lines[1].y - panel.lines[0].y).toBe(CARD_LINE_STEP);
  });
});
