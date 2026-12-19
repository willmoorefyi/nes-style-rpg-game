/**
 * Pass ID (the item detail view, 2026-12-18): the weapon pictures of the shop and item-menu cards
 * (assets/sprites/weapon-portraits-{px,soft}.png and weapon-portraits.json, built by assets-src/gen/weapon_portrait.py).
 * A play test: a weapon without a picture, or a frame outside its page, breaks a card. The byte-for-byte rebuild is
 * `weaponPortraitsRebuild.test.ts` (verify).
 */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { describe, expect, it } from 'vitest';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import type { PortraitMeta } from '../../src/rendering/WeaponPortraits.js';

const DIR = 'assets/sprites';
const meta = JSON.parse(readFileSync(`${DIR}/weapon-portraits.json`, 'utf8')) as PortraitMeta;
const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as Array<{ id: string; type: string }>;
const weapons = items.filter((i) => i.type === 'weapon').map((i) => i.id);

describe('pass ID: the weapon portrait pages', () => {
  it('every weapon of items.yaml has a frame, and no other id has one', () => {
    expect(weapons.length).toBe(43);
    expect(Object.keys(meta.frames).sort()).toEqual([...weapons].sort());
  });

  it('every frame lies inside its page, is cropped to the weapon and has no pink edge or cyan grip-dot pixel', () => {
    const pages = { px: readRgbaPng(`${DIR}/${meta.pages.px}`), soft: readRgbaPng(`${DIR}/${meta.pages.soft}`) };
    for (const [id, f] of Object.entries(meta.frames)) {
      const page = pages[f.page];
      expect(f.x >= 0 && f.y >= 0 && f.w > 0 && f.h > 0 && f.x + f.w <= page.width && f.y + f.h <= page.height, id).toBe(true);
      expect(f.artPx, id).toBeGreaterThanOrEqual(6);
      let pink = 0;
      let cyan = 0;
      let edge = 0;
      for (let y = f.y; y < f.y + f.h; y++) {
        for (let x = f.x; x < f.x + f.w; x++) {
          const i = (y * page.width + x) * 4;
          const [r, g, b, a] = [page.data[i], page.data[i + 1], page.data[i + 2], page.data[i + 3]];
          if (a === 0) continue;
          if (a < 255 && r > 150 && b > 150 && g < 120) pink++;
          if (r < 90 && g > 180 && b > 180) cyan++;
          if (x === f.x || y === f.y || x === f.x + f.w - 1 || y === f.y + f.h - 1) edge++;
        }
      }
      expect({ id, pink, cyan }).toEqual({ id, pink: 0, cyan: 0 });
      expect(edge, `${id}: the frame touches the weapon`).toBeGreaterThan(0);
    }
  });

  it('the pixel page holds the hard-edged sheets at one px per art px: binary alpha', () => {
    const page = readRgbaPng(`${DIR}/${meta.pages.px}`);
    let part = 0;
    for (let i = 3; i < page.data.length; i += 4) if (page.data[i] !== 0 && page.data[i] !== 255) part++;
    expect(part).toBe(0);
    expect(Object.values(meta.frames).filter((f) => f.page === 'px').length).toBe(21);
  });

  it('the tool selftest passes', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/gen/weapon_portrait.py', 'selftest'], { encoding: 'utf8' });
    expect(out).toContain('selftest: OK');
  });
});
