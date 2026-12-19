/**
 * Pass IA (item art; was pass ID's weaponPortraits.test.ts): the pictures of the shop and item-menu cards
 * (assets/sprites/item-portraits-<n>.png and item-portraits.json, built by assets-src/gen/item_portrait.py) against
 * items.yaml and assets-src/gen/item_art.yaml. A play test: an item with neither a picture nor a `pending` row, or a
 * frame outside its page, breaks a card. The byte-for-byte rebuild is `itemPortraitsRebuild.test.ts` (verify).
 */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { describe, expect, it } from 'vitest';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import type { PortraitMeta } from '../../src/rendering/ItemPortraits.js';

const DIR = 'assets/sprites';
const meta = JSON.parse(readFileSync(`${DIR}/item-portraits.json`, 'utf8')) as PortraitMeta;
const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as Array<{ id: string; type: string }>;
const art = parse(readFileSync('assets-src/gen/item_art.yaml', 'utf8')) as {
  sheets: Record<string, { file: string; sha256: string; boxes: Record<string, number[]> }>;
  items: Record<string, { sheet: string; brief: string }>;
  pending: string[];
};
const ids = items.map((i) => i.id);
const weapons = items.filter((i) => i.type === 'weapon').map((i) => i.id);
const frames = Object.entries(meta.frames);
/** The number of pictures: 114, every one a card-only picture (`src: art`), with `pending` empty (the pass IA result,
 *  2026-12-19: all 17 sheets recorded). It was 43 battle shapes and 114 pending before the first sheet. */
const FRAMES = 114;
const PENDING = 0;

describe('pass IA: the item picture pages', () => {
  it('every item has a picture or is pending; a card-only picture is never pending; the counts are pinned', () => {
    expect(ids.length).toBe(114);
    expect(weapons.length).toBe(43);
    expect(frames.length).toBe(FRAMES);
    expect(art.pending.length).toBe(PENDING);
    expect(new Set(art.pending).size).toBe(art.pending.length);
    for (const id of ids) expect(id in meta.frames || art.pending.includes(id), `${id}: a picture or pending`).toBe(true);
    for (const [id, f] of frames) {
      expect(ids, `${id}: a frame for an item`).toContain(id);
      // a pending id may still show its battle shape (a weapon); once its own picture is recorded it leaves `pending`
      expect(art.pending.includes(id), `${id}: pending exactly while it has no card-only picture`).toBe(f.src === 'shape');
      if (f.src === 'shape') expect(weapons, `${id}: only a weapon is cut from a battle shape`).toContain(id);
    }
    for (const id of weapons) expect(id in meta.frames, `${id}: a weapon always has a picture`).toBe(true);
    expect(frames.filter(([, f]) => f.src === 'art').length).toBe(114);
    expect(meta.pages.length).toBe(3);
  });

  it('item_art.yaml: a one-line brief and a sheet for every item (43 weapons on pw1..pw8, 71 others on pi1..pi9)', () => {
    expect(Object.keys(art.items).sort()).toEqual([...ids].sort());
    const sheets = new Map<string, string[]>();
    for (const [id, row] of Object.entries(art.items)) {
      expect(row.brief.trim().length, `${id}: a brief`).toBeGreaterThan(10);
      expect(row.brief.includes('\n'), `${id}: one line`).toBe(false);
      expect(row.sheet, id).toMatch(weapons.includes(id) ? /^pw[1-8][a-z]?$/ : /^pi[1-9][a-z]?$/);
      sheets.set(row.sheet, [...(sheets.get(row.sheet) ?? []), id]);
    }
    for (const [sheet, on] of sheets) expect(on.length, `${sheet}: at most 6 rows or 9 cells`).toBeLessThanOrEqual(sheet.startsWith('pw') ? 6 : 9);
    for (const [sheet, s] of Object.entries(art.sheets)) expect(s.file, sheet).toBe(`user_art/items/${sheet}.png`);
  });

  it('version 2: a list of pages, each at most 2048 px a side and of one scale mode', () => {
    expect(meta.version).toBe(2);
    expect(meta.pages.every((p, i) => p === `item-portraits-${i + 1}.png`)).toBe(true);
    meta.pages.forEach((file, n) => {
      const page = readRgbaPng(`${DIR}/${file}`);
      expect(Math.max(page.width, page.height), file).toBeLessThanOrEqual(2048);
      const on = frames.filter(([, f]) => f.page === n);
      expect(on.length, `${file} holds a frame`).toBeGreaterThan(0);
      expect(new Set(on.map(([, f]) => f.mode)).size, `${file}: one scale mode`).toBe(1);
    });
    // a card-only picture is always a soft frame (linear page)
    for (const [id, f] of frames) if (f.src === 'art') expect(f.mode, id).toBe('soft');
  });

  it('every frame lies inside its page, is cropped to the picture and has no pink edge; a battle shape has no grip-dot cyan', () => {
    const pages = meta.pages.map((file) => readRgbaPng(`${DIR}/${file}`));
    for (const [id, f] of frames) {
      const page = pages[f.page];
      expect(f.x >= 0 && f.y >= 0 && f.w > 0 && f.h > 0 && f.x + f.w <= page.width && f.y + f.h <= page.height, id).toBe(true);
      expect(f.artPx, id).toBeGreaterThanOrEqual(f.src === 'art' ? 4 : 6);
      let pink = 0;
      let cyan = 0;
      let edge = 0;
      for (let y = f.y; y < f.y + f.h; y++) {
        for (let x = f.x; x < f.x + f.w; x++) {
          const i = (y * page.width + x) * 4;
          const [r, g, b, a] = [page.data[i], page.data[i + 1], page.data[i + 2], page.data[i + 3]];
          if (a === 0) continue;
          if (a < 255 && r > 150 && b > 150 && g < 120) pink++;
          if (f.src === 'shape' && r < 90 && g > 180 && b > 180) cyan++;   // a card-only picture keeps its own cyan
          if (x === f.x || y === f.y || x === f.x + f.w - 1 || y === f.y + f.h - 1) edge++;
        }
      }
      expect({ id, pink, cyan }).toEqual({ id, pink: 0, cyan: 0 });
      expect(edge, `${id}: the frame touches the picture`).toBeGreaterThan(0);
    }
  });

  // goes with the removals after the user's final sign-off (docs/ITEM_ART_PLAN.md 3.5): the pixel page
  // since the result (2026-12-19) no frame is a battle shape, so the build emits no px page and the loop is empty
  it('a px page holds the hard-edged sheets at one px per art px: binary alpha (no px frame is left)', () => {
    const px = frames.filter(([, f]) => f.mode === 'px');
    for (const n of new Set(px.map(([, f]) => f.page))) {
      const page = readRgbaPng(`${DIR}/${meta.pages[n]}`);
      let part = 0;
      for (let i = 3; i < page.data.length; i += 4) if (page.data[i] !== 0 && page.data[i] !== 255) part++;
      expect(part, meta.pages[n]).toBe(0);
    }
    expect(px.every(([, f]) => f.src === 'shape')).toBe(true);
    expect(px.length).toBe(0);
  });

  it('the tool selftest passes (the grip-dot fill, a cyan card-only item, a recorded sheet and its redo sheet)', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/gen/item_portrait.py', 'selftest'], { encoding: 'utf8' });
    expect(out).toContain('selftest: OK');
  });
});
