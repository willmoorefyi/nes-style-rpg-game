/** Pass ID (the item detail view, 2026-12-18): the item card with an injected portrait source (nothing is fetched). */
import { beforeAll, describe, expect, it, vi } from 'vitest';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { ItemDetailCard, CARD_LINE_STEP } from '../../src/ui/itemDetail/ItemDetailCard.js';
import { portraitScale } from '../../src/ui/itemDetail/portraitScale.js';
import { SHOP_CARD_CHARS } from '../../src/ui/itemDetail/itemDetailLines.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { portraitMeta, stubPortraits } from '../helpers/portraitStub.js';

beforeAll(loadRealRegistries);

const AREA = { width: 648, imageHeight: 150 };
const make = (portraits = stubPortraits()) => ({
  portraits, card: new ItemDetailCard({ ...AREA, chars: SHOP_CARD_CHARS, portraits }),
});
const item = (id: string) => ItemRegistry.getItem(id)!;

describe('pass ID: the item card', () => {
  it('a weapon: the picture in its area, the text under it', () => {
    const { card } = make();
    card.show(item('flame_sword'));
    expect(card.imageId).toBe('flame_sword');
    const r = card.imageRect!;
    expect(r.x >= 0 && r.y >= 0 && r.x + r.width <= AREA.width + 0.5 && r.y + r.height <= AREA.imageHeight + 0.5).toBe(true);
    expect(card.lines[0]).toEqual({ text: 'Flame Sword  Sword', y: AREA.imageHeight + 8 });
    expect(card.lines.map((l) => l.y)).toEqual(card.lines.map((_, i) => AREA.imageHeight + 8 + i * CARD_LINE_STEP));
    expect(card.cardHeight).toBe(AREA.imageHeight + 8 + 5 * CARD_LINE_STEP);
  });

  it('pass IA: an item without a frame in the index (a stub index that lacks it): no picture and no picture area', () => {
    const { card, portraits } = make(stubPortraits({ missing: ['ribbon', 'potion'] }));
    card.show(item('ribbon'));
    expect(card.imageId).toBeNull();
    expect(card.lines[0]).toEqual({ text: 'Ribbon  Helmet', y: 0 });
    card.show(item('potion'));
    expect(card.lines).toEqual([{ text: 'Potion  Item', y: 0 }]);
    expect(portraits.loads).toBe(0);
    card.show(undefined);
    expect(card.lines).toEqual([]);
    expect(card.cardHeight).toBe(0);
  });

  it('pass IA: any item with a frame has the picture and its area: armour, a consumable, a key item', () => {
    const { card } = make(stubPortraits({ extra: { ribbon: { w: 150, h: 120 }, potion: { w: 110, h: 150 }, lute: { w: 150, h: 150 } } }));
    for (const [id, title] of [['ribbon', 'Ribbon  Helmet'], ['potion', 'Potion  Item'], ['lute', 'Lute  Item']] as const) {
      card.show(item(id));
      expect(card.imageId).toBe(id);
      expect(card.lines[0]).toEqual({ text: title, y: AREA.imageHeight + 8 });
      const r = card.imageRect!;
      expect(r.y >= 0 && r.y + r.height <= AREA.imageHeight + 0.5 && r.x >= 0 && r.x + r.width <= AREA.width).toBe(true);
      // a picture stored at about 150 px is shown at 1x in the shop: never shrunk, at most 2x
      expect(card.imageScale).toBeGreaterThanOrEqual(1);
      expect(card.imageScale).toBeLessThanOrEqual(2);
    }
  });

  it('pass IA result (2026-12-19): the committed pictures in the shop area (648 x 150): measured scale 0.746 (black_robe) to 2', () => {
    const scales = Object.entries(portraitMeta().frames).map(([id, f]) => ({ id, s: portraitScale(f, AREA.width, AREA.imageHeight) }));
    expect(scales).toHaveLength(114);
    const low = scales.reduce((a, b) => (b.s < a.s ? b : a));
    expect(low.id).toBe('black_robe');
    expect(low.s).toBeCloseTo(0.746, 3);
    expect(Math.max(...scales.map((x) => x.s))).toBe(2);
  });

  it('pass IA: the area is decided from the index, so nothing moves when the page loads', async () => {
    const { card, portraits } = make(stubPortraits({ loaded: false }));
    card.show(item('rapier'));
    const before = card.lines;
    expect(card.imageId).toBeNull();
    expect(before[0].y).toBe(AREA.imageHeight + 8);
    expect(portraits.loads).toBe(1);
    await portraits.finish();
    expect(card.imageId).toBe('rapier');
    expect(card.lines).toEqual(before);
  });

  it('pass IA: before the index is known no item has an area; the scene shows the card again once it is', async () => {
    const { card, portraits } = make(stubPortraits({ index: false }));
    card.show(item('rapier'));
    expect(card.lines[0].y).toBe(0);
    expect(portraits.loads).toBe(0);
    await portraits.finishIndex();
    card.show(item('rapier'));
    expect(card.lines[0].y).toBe(AREA.imageHeight + 8);
    expect(card.imageId).toBe('rapier');
    // an index that failed to load: text cards only
    const failed = make(stubPortraits({ index: false }));
    await failed.portraits.finishIndex(false);
    failed.card.show(item('rapier'));
    expect(failed.card.lines[0].y).toBe(0);
    expect(failed.card.imageId).toBeNull();
  });

  it('a load that ends after the cursor moved on draws nothing for the old item', async () => {
    const { card, portraits } = make(stubPortraits({ loaded: false, missing: ['ribbon'] }));
    card.show(item('rapier'));
    card.show(item('ribbon'));
    await portraits.finish();
    expect(card.imageId).toBeNull();
    expect(card.imageRect).toBeNull();
    card.show(item('rapier'));
    card.show(item('hammer'));
    expect(card.imageId).toBe('hammer');
  });

  it('a load that rejects: no picture, one logged error, the text stays', async () => {
    const err = vi.spyOn(console, 'error').mockImplementation(() => undefined);
    const { card, portraits } = make(stubPortraits({ loaded: false }));
    card.show(item('rapier'));
    await portraits.finish(false);
    await Promise.resolve();
    expect(card.imageId).toBeNull();
    expect(card.lines[0].text).toBe('Rapier');
    expect(err).toHaveBeenCalledTimes(1);
    expect(String(err.mock.calls[0][0])).toContain('rapier');
    err.mockRestore();
  });

  // the px half goes with the removals after the user's final sign-off (docs/ITEM_ART_PLAN.md 3.5)
  it('every picture: a px frame at a whole number of px per art px (at most twice the sheet), a soft frame at most 2', () => {
    const { card } = make();
    const frames = portraitMeta().frames;
    for (const [id, f] of Object.entries(frames)) {
      for (const [w, h] of [[648, 150], [796, 220]] as const) {
        const s = portraitScale(f, w, h);
        expect(f.w * s <= w + 1e-6 && f.h * s <= h + 1e-6, `${id} fits ${w} x ${h}`).toBe(true);
        if (f.mode === 'px') {
          expect(Number.isInteger(s) && s >= 1 && s <= 2 * f.artPx, `${id}: ${s}`).toBe(true);
        } else {
          expect(s, id).toBeLessThanOrEqual(2);
        }
      }
      card.show(item(id));
      expect(card.imageScale, id).toBe(portraitScale(f, AREA.width, AREA.imageHeight));
    }
    // the sheets' own size is reached in the shop: 8 display px per art px (w3: 6)
    for (const [id, f] of Object.entries(frames)) if (f.mode === 'px') expect(portraitScale(f, 648, 150), id).toBeGreaterThanOrEqual(f.artPx);
  });
});
