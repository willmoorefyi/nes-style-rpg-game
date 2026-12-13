/**
 * Minimal PNG reader for tests: decodes non-interlaced 8-bit RGBA / RGB and 1-8-bit palette PNGs (what the asset pipeline writes) with
 * node:zlib, so tests can measure the committed art (e.g. opaque insets of atlas cells) without a dependency.
 */
import { readFileSync, statSync } from 'node:fs';
import { inflateSync } from 'node:zlib';

export interface RgbaImage { width: number; height: number; data: Uint8Array }

/** PNG scanline unfiltering (RFC 2083 6), one loop per filter type (TS2-2: the generic per-byte branch was the
 *  helper's cost). `raw` is the inflated IDAT, `stride` the bytes per row, `bpp` the filter step. */
export function unfilter(raw: Uint8Array, stride: number, height: number, bpp: number): Uint8Array {
  const data = new Uint8Array(stride * height);
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)];
    const src = y * (stride + 1) + 1;
    const dst = y * stride;
    const up = dst - stride;
    if (filter === 0) {
      data.set(raw.subarray(src, src + stride), dst);
    } else if (filter === 1) {
      for (let x = 0; x < stride; x++) data[dst + x] = (raw[src + x] + (x >= bpp ? data[dst + x - bpp] : 0)) & 0xff;
    } else if (filter === 2) {
      if (y === 0) data.set(raw.subarray(src, src + stride), dst);
      else for (let x = 0; x < stride; x++) data[dst + x] = (raw[src + x] + data[up + x]) & 0xff;
    } else if (filter === 3) {
      for (let x = 0; x < stride; x++) {
        const a = x >= bpp ? data[dst + x - bpp] : 0;
        const b = y > 0 ? data[up + x] : 0;
        data[dst + x] = (raw[src + x] + ((a + b) >> 1)) & 0xff;
      }
    } else {                       // 4, Paeth (any other value too, as the generic loop treated it)
      for (let x = 0; x < stride; x++) {
        const a = x >= bpp ? data[dst + x - bpp] : 0;
        const b = y > 0 ? data[up + x] : 0;
        const c = x >= bpp && y > 0 ? data[up + x - bpp] : 0;
        const p = a + b - c;
        const pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
        data[dst + x] = (raw[src + x] + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c)) & 0xff;
      }
    }
  }
  return data;
}

function decodeRgbaPng(path: string): RgbaImage {
  const buf = readFileSync(path);
  let off = 8;
  let width = 0, height = 0, bpp = 4, depth = 8;
  let plte: Buffer | null = null, trns: Buffer | null = null;
  const idat: Buffer[] = [];
  while (off < buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.toString('ascii', off + 4, off + 8);
    const body = buf.subarray(off + 8, off + 8 + len);
    if (type === 'IHDR') {
      width = body.readUInt32BE(0);
      height = body.readUInt32BE(4);
      const [d, colour, , , interlace] = [body[8], body[9], body[10], body[11], body[12]];
      depth = d;
      bpp = colour === 2 ? 3 : colour === 3 ? 1 : 4;   // CS-2 fix: RGB (screenshots) and palette (map chunks) too
      // classic pass B: a palette chunk of 2-16 colours is written at 1-4 bits per index (save_chunk's optimize)
      const ok = colour === 3 ? [1, 2, 4, 8].includes(depth) : depth === 8 && [2, 6].includes(colour);
      if (!ok || interlace !== 0) {
        throw new Error(`readRgbaPng: ${path} is not 8-bit non-interlaced RGBA (depth ${depth}, colour ${colour}, interlace ${interlace})`);
      }
    } else if (type === 'IDAT') idat.push(body);
    else if (type === 'PLTE') plte = body;
    else if (type === 'tRNS') trns = body;
    else if (type === 'IEND') break;
    off += 12 + len;
  }
  const raw = inflateSync(Buffer.concat(idat));
  const stride = bpp === 1 ? Math.ceil((width * depth) / 8) : width * bpp;
  const data = unfilter(raw, stride, height, bpp);
  if (bpp === 4) return { width, height, data };
  const rgba = new Uint8Array(width * height * 4);
  if (bpp === 1) {
    const per = 8 / depth, mask = (1 << depth) - 1;
    for (let i = 0; i < width * height; i++) {
      const [x, y] = [i % width, Math.floor(i / width)];
      const k = (data[y * stride + Math.floor(x / per)] >> ((per - 1 - (x % per)) * depth)) & mask;
      rgba[i * 4] = plte![k * 3]; rgba[i * 4 + 1] = plte![k * 3 + 1]; rgba[i * 4 + 2] = plte![k * 3 + 2];
      rgba[i * 4 + 3] = trns && k < trns.length ? trns[k] : 255;
    }
    return { width, height, data: rgba };
  }
  for (let i = 0, j = 0; i < data.length; i += 3, j += 4) { rgba[j] = data[i]; rgba[j + 1] = data[i + 1]; rgba[j + 2] = data[i + 2]; rgba[j + 3] = 255; }
  return { width, height, data: rgba };
}

/** TS2-2: this test file's decoded images by path, with the file's size and mtime (a changed file decodes again). */
const decoded = new Map<string, { size: number; mtimeMs: number; img: RgbaImage }>();

/** The decoded PNG at `path`: decoded once per test file and copied per call (a caller may write into its pixels). */
export function readRgbaPng(path: string): RgbaImage {
  const st = statSync(path);
  let hit = decoded.get(path);
  if (!hit || hit.size !== st.size || hit.mtimeMs !== st.mtimeMs) {
    hit = { size: st.size, mtimeMs: st.mtimeMs, img: decodeRgbaPng(path) };
    decoded.set(path, hit);
  }
  return { width: hit.img.width, height: hit.img.height, data: hit.img.data.slice() };
}

/** Bounding box [left, top, right, bottom) of the pixels with alpha > 0 inside a cell, relative to the cell; null if empty. */
export function opaqueBounds(img: RgbaImage, x0: number, y0: number, w: number, h: number): [number, number, number, number] | null {
  let l = w, t = h, r = -1, b = -1;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      if (img.data[((y0 + y) * img.width + x0 + x) * 4 + 3] === 0) continue;
      if (x < l) l = x;
      if (x > r) r = x;
      if (y < t) t = y;
      if (y > b) b = y;
    }
  }
  return r < 0 ? null : [l, t, r + 1, b + 1];
}

/**
 * The alpha channel of a non-interlaced 8-bit PNG, RGBA (colour type 6) or palette-indexed (colour type 3, alpha from
 * its tRNS chunk, 1-8 bits per index; what build_map.save_chunk writes for the map chunks), row-major, one byte
 * per pixel.
 */
export function readPngAlpha(path: string): { width: number; height: number; alpha: Uint8Array } {
  const buf = readFileSync(path);
  let off = 8;
  let width = 0, height = 0, colour = 0, depth = 8;
  let trns: Uint8Array = new Uint8Array(0);
  const idat: Buffer[] = [];
  while (off < buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.toString('ascii', off + 4, off + 8);
    const body = buf.subarray(off + 8, off + 8 + len);
    if (type === 'IHDR') {
      width = body.readUInt32BE(0);
      height = body.readUInt32BE(4);
      depth = body[8];
      colour = body[9];
      if (body[12] !== 0 || !((colour === 6 && depth === 8) || (colour === 3 && [1, 2, 4, 8].includes(depth)))) {
        throw new Error(`readPngAlpha: ${path} is not a non-interlaced 8-bit RGBA or indexed PNG`);
      }
    } else if (type === 'tRNS') trns = new Uint8Array(body);
    else if (type === 'IDAT') idat.push(body);
    else if (type === 'IEND') break;
    off += 12 + len;
  }
  const bpp = colour === 6 ? 4 : 1;                 // filter step in bytes (1 for sub-byte indices)
  const raw = inflateSync(Buffer.concat(idat));
  const stride = colour === 6 ? width * 4 : Math.ceil((width * depth) / 8);
  const data = unfilter(raw, stride, height, bpp);
  const alpha = new Uint8Array(width * height);
  const per = 8 / depth, mask = (1 << depth) - 1;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      if (colour === 6) {
        alpha[y * width + x] = data[y * stride + x * 4 + 3];
        continue;
      }
      const byte = data[y * stride + Math.floor(x / per)];
      const idx = (byte >> ((per - 1 - (x % per)) * depth)) & mask;
      alpha[y * width + x] = idx < trns.length ? trns[idx] : 255;
    }
  }
  return { width, height, alpha };
}
