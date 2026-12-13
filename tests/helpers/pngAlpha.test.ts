/**
 * TS2-2 (docs/TEST_SPEED_PLAN_2.md): the test PNG reader's unfilter, one loop per filter type, gives byte for byte
 * what the generic per-byte loop gave (the reference below, kept as it was), for every filter and step; and the
 * per-file decode memo hands out copies and decodes a changed file again.
 */
import { copyFileSync, mkdtempSync, utimesSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { readPngAlpha, readRgbaPng, unfilter } from './pngAlpha.js';

function paeth(a: number, b: number, c: number): number {
  const p = a + b - c;
  const pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
  return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
}

/** The reader's loop before TS2-2. */
function reference(raw: Uint8Array, stride: number, height: number, bpp: number): Uint8Array {
  const data = new Uint8Array(stride * height);
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)];
    const src = y * (stride + 1) + 1;
    const dst = y * stride;
    for (let x = 0; x < stride; x++) {
      const v = raw[src + x];
      const a = x >= bpp ? data[dst + x - bpp] : 0;
      const b = y > 0 ? data[dst - stride + x] : 0;
      const c = x >= bpp && y > 0 ? data[dst - stride + x - bpp] : 0;
      const pred = filter === 0 ? 0 : filter === 1 ? a : filter === 2 ? b : filter === 3 ? (a + b) >> 1 : paeth(a, b, c);
      data[dst + x] = (v + pred) & 0xff;
    }
  }
  return data;
}

/** A seeded byte stream (xorshift). */
function bytes(n: number, seed: number): Uint8Array {
  const out = new Uint8Array(n);
  let s = seed >>> 0 || 1;
  for (let i = 0; i < n; i++) {
    s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0;
    out[i] = s & 0xff;
  }
  return out;
}

describe('TS2-2: the test PNG reader', () => {
  for (const bpp of [1, 3, 4]) {
    it(`unfilter equals the generic loop, step ${bpp}: every filter 0-4 (and an out-of-range one) on every row order`, () => {
      const stride = bpp * 37 + 1, height = 60;
      for (let seed = 1; seed <= 8; seed++) {
        const raw = bytes((stride + 1) * height, seed * 7919 + bpp);
        for (let y = 0; y < height; y++) raw[y * (stride + 1)] = (y * seed + (y >> 2)) % (seed === 8 ? 6 : 5);
        expect(unfilter(raw, stride, height, bpp)).toEqual(reference(raw, stride, height, bpp));
      }
    });
  }

  it('readRgbaPng hands out a copy per call and decodes a changed file again; readPngAlpha agrees with it', () => {
    const dir = mkdtempSync(join(tmpdir(), 'pngmemo-'));
    const a = join(dir, 'a.png');
    copyFileSync('assets/sprites/vehicles.png', a);
    const one = readRgbaPng(a);
    const two = readRgbaPng(a);
    expect(two.data).not.toBe(one.data);
    expect(two).toEqual(one);
    one.data[3] ^= 0xff;
    expect(readRgbaPng(a).data[3]).toBe(two.data[3]);
    const alpha = readPngAlpha(a).alpha;
    for (let i = 0; i < alpha.length; i += 97) expect(alpha[i]).toBe(two.data[i * 4 + 3]);
    copyFileSync('assets/sprites/characters.png', a);
    utimesSync(a, new Date(), new Date(Date.now() + 5000));
    const other = readRgbaPng(a);
    expect([other.width, other.height]).not.toEqual([one.width, one.height]);
  });
});
