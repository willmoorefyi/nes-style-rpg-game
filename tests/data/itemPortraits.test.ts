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
const classic = parse(readFileSync('assets/data/items.yaml', 'utf8')) as Array<{ id: string; type: string }>;
/** Pass RG (docs/REMIX_GEAR_PLAN.md): the Remix gear records get card pictures too; no game code loads them yet. */
const remix = parse(readFileSync('assets/data/remix/items.yaml', 'utf8')) as Array<{ id: string; type: string }>;
const items = [...classic, ...remix];
const art = parse(readFileSync('assets-src/gen/item_art.yaml', 'utf8')) as {
  sheets: Record<string, { file: string; sha256: string; boxes: Record<string, number[]> }>;
  items: Record<string, { sheet: string; brief: string }>;
  pending: string[];
};
const ids = items.map((i) => i.id);
const weapons = items.filter((i) => i.type === 'weapon').map((i) => i.id);
const frames = Object.entries(meta.frames);
/** The number of pictures: 114, every one a card-only picture, with `pending` empty (the pass IA result, 2026-12-19:
 *  all 17 sheets recorded). Pass RG (2026-12-20) added the 133 Remix gear records and recorded their 25 sheets
 *  (rw1..rw21, ri1..ri7; pass RP3 added rw20 and ri7, pass RW the six of rw21), so there are 263 pictures and `pending` is empty again. */
const FRAMES = 263;
const PENDING = 0;

describe('pass IA: the item picture pages', () => {
  it('every item has a picture or is pending, never both; the counts are pinned', () => {
    expect(classic.length).toBe(114);
    expect(remix.length).toBe(149);
    expect(weapons.length).toBe(43 + 87);
    expect(frames.length).toBe(FRAMES);
    expect(art.pending.length).toBe(PENDING);
    expect(new Set(art.pending).size).toBe(art.pending.length);
    for (const id of ids) expect(id in meta.frames || art.pending.includes(id), `${id}: a picture or pending`).toBe(true);
    for (const [id, f] of frames) {
      expect(ids, `${id}: a frame for an item`).toContain(id);
      expect(art.pending, `${id}: an item with a picture is not pending`).not.toContain(id);
      expect(Object.keys(f).sort(), id).toEqual(['h', 'page', 'w', 'x', 'y']);
    }
    expect(meta.pages.length).toBe(7);
  });

  it('item_art.yaml: a one-line brief and a sheet for every item (classic: 43 weapons on pw1..pw8, 71 others on pi1..pi9; Remix: 87 weapons on rw1..rw21, 62 others on ri1..ri7)', () => {
    expect(Object.keys(art.items).sort()).toEqual([...ids].sort());
    const sheets = new Map<string, string[]>();
    for (const [id, row] of Object.entries(art.items)) {
      expect(row.brief.trim().length, `${id}: a brief`).toBeGreaterThan(10);
      expect(row.brief.includes('\n'), `${id}: one line`).toBe(false);
      expect(row.sheet, id).toMatch(weapons.includes(id) ? /^(pw[1-8]|rw[12]?[0-9])[a-z]?$/ : /^(pi[1-9]|ri[1-7])[a-z]?$/);
      sheets.set(row.sheet, [...(sheets.get(row.sheet) ?? []), id]);
    }
    for (const [sheet, on] of sheets) expect(on.length, `${sheet}: at most 6 rows or 9 cells`).toBeLessThanOrEqual(/^[pr]w/.test(sheet) ? 6 : 9);
    for (const [sheet, s] of Object.entries(art.sheets)) expect(s.file, sheet).toBe(`user_art/items/${sheet}.png`);
  });

  it('version 3: a list of pages, each at most 2048 px a side', () => {
    expect(meta.version).toBe(3);
    expect(meta.pages.every((p, i) => p === `item-portraits-${i + 1}.png`)).toBe(true);
    meta.pages.forEach((file, n) => {
      const page = readRgbaPng(`${DIR}/${file}`);
      expect(Math.max(page.width, page.height), file).toBeLessThanOrEqual(2048);
      const on = frames.filter(([, f]) => f.page === n);
      expect(on.length, `${file} holds a frame`).toBeGreaterThan(0);
    });
  });

  it('every frame lies inside its page, is cropped to the picture and has no pink edge', () => {
    const pages = meta.pages.map((file) => readRgbaPng(`${DIR}/${file}`));
    for (const [id, f] of frames) {
      const page = pages[f.page];
      expect(f.x >= 0 && f.y >= 0 && f.w > 0 && f.h > 0 && f.x + f.w <= page.width && f.y + f.h <= page.height, id).toBe(true);
      let pink = 0;
      let edge = 0;
      for (let y = f.y; y < f.y + f.h; y++) {
        for (let x = f.x; x < f.x + f.w; x++) {
          const i = (y * page.width + x) * 4;
          const [r, g, b, a] = [page.data[i], page.data[i + 1], page.data[i + 2], page.data[i + 3]];
          if (a === 0) continue;
          if (a < 255 && r > 150 && b > 150 && g < 120) pink++;
          if (x === f.x || y === f.y || x === f.x + f.w - 1 || y === f.y + f.h - 1) edge++;
        }
      }
      expect({ id, pink }).toEqual({ id, pink: 0 });
      expect(edge, `${id}: the frame touches the picture`).toBeGreaterThan(0);
    }
  });

  it('the tool selftest passes (the cut, a cyan item, a recorded sheet and its redo sheet)', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/gen/item_portrait.py', 'selftest'], { encoding: 'utf8' });
    expect(out).toContain('selftest: OK');
  });
});
