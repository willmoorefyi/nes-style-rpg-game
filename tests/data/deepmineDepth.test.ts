/**
 * Playtest fix 2 (CS-L150): the Duergar Deepmine B2's Gap over depth layers. The compiled map carries `art.depth`
 * (valid, its images on disk); the Gap's void cells are clear in the below chunks (so the layers show through) and
 * every other cell is opaque; both trestles cross the Gap inside a depth rect. The validator refuses bad entries.
 */
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { readPngAlpha } from '../helpers/pngAlpha.js';
import { validateDepthArt } from '../../src/core/schemaValidationDepth.js';
import type { DepthArt } from '../../src/types/index.js';

const id = 'ert-deepmine-b2';
const map = parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf8'));
const src = parse(readFileSync(`assets-src/maps/${id}.yaml`, 'utf8'));
const rows: string[] = (src.ground as string).trimEnd().split('\n');
const depth = map.art.depth as DepthArt;
const void_ = (x: number, y: number): boolean => rows[y]?.[x] === 'x';
const inRect = (x: number, y: number): boolean => depth.rects.some(([a, b, c, d]) => a <= x && x <= c && b <= y && y <= d);

const pngs = new Map<number, ReturnType<typeof readPngAlpha>>();
function alphaAt(x: number, y: number): number {
  const { tile, chunk } = map.art;
  const cols = Math.ceil(map.width / chunk);
  const i = Math.floor(y / chunk) * cols + Math.floor(x / chunk);
  const png = pngs.get(i) ?? readPngAlpha(map.art.below[i]);
  pngs.set(i, png);
  const px = (x % chunk) * tile + tile / 2;
  const py = (y % chunk) * tile + tile / 2;
  return png.alpha[py * png.width + px];
}

describe('the Deepmine B2 depth layers', () => {
  it('art.depth is valid and its two layers are on disk, far (deeper) first', () => {
    expect(() => validateDepthArt(depth, map.width, map.height)).not.toThrow();
    expect(depth.layers.map((l) => l.image)).toEqual(['assets/sprites/depth/deepmine_far.png', 'assets/sprites/depth/deepmine_mid.png']);
    expect(depth.layers[0].factor).toBeLessThan(depth.layers[1].factor);
    for (const l of depth.layers) expect(existsSync(l.image)).toBe(true);
  });

  it('the far layer is opaque, the mid layer clear between its pieces', () => {
    const far = readPngAlpha(depth.layers[0].image).alpha;
    const mid = readPngAlpha(depth.layers[1].image).alpha;
    expect(far.every((a) => a === 255)).toBe(true);
    const clear = mid.filter((a) => a === 0).length / mid.length;
    expect(clear).toBeGreaterThan(0.5);
    expect(mid.every((a) => a === 0 || a === 255)).toBe(true);
  });

  it('the Gap is clear in the chunks away from its rim and the rails; every other cell is opaque', () => {
    const rails = new Set((map.conveyors as { path: [number, number][] }[]).flatMap((c) => c.path.map(([x, y]) => `${x},${y}`)));
    let clear = 0;
    for (let y = 1; y < map.height - 1; y++) {
      for (let x = 1; x < map.width - 1; x++) {
        if (!void_(x, y)) { expect(alphaAt(x, y), `${x},${y}`).toBe(255); continue; }
        expect(inRect(x, y), `${x},${y} is void outside every depth rect`).toBe(true);
        let deep = true;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) deep &&= void_(x + dx, y + dy) && !rails.has(`${x + dx},${y + dy}`);
        if (!deep) continue;
        expect(alphaAt(x, y), `${x},${y}`).toBe(0);
        clear++;
      }
    }
    expect(clear).toBeGreaterThan(30);                       // 46 at CS-L150
  });

  it('both trestles cross the Gap (rail-only cells over the void, inside a depth rect)', () => {
    for (const c of map.conveyors as { id: string; path: [number, number][] }[]) {
      const over = c.path.filter(([x, y]) => void_(x, y));
      expect(over.length, c.id).toBeGreaterThan(40);
      expect(over.every(([x, y]) => inRect(x, y)), c.id).toBe(true);
    }
  });

  it('the validator refuses a bad depth', () => {
    const ok = { rects: [[0, 0, 1, 1]], layers: [{ image: 'a.png', factor: 0.5 }] };
    expect(() => validateDepthArt(ok, 4, 4)).not.toThrow();
    expect(() => validateDepthArt({ ...ok, rects: [] }, 4, 4)).toThrow(/rects/);
    expect(() => validateDepthArt({ ...ok, rects: [[0, 0, 4, 1]] }, 4, 4)).toThrow(/rects\[0\]/);
    expect(() => validateDepthArt({ ...ok, rects: [[2, 0, 1, 1]] }, 4, 4)).toThrow(/rects\[0\]/);
    expect(() => validateDepthArt({ ...ok, layers: [{ image: 'a.png', factor: 1 }] }, 4, 4)).toThrow(/factor/);
    expect(() => validateDepthArt({ ...ok, layers: [{ image: '', factor: 0.5 }] }, 4, 4)).toThrow(/image/);
    expect(() => validateDepthArt({ ...ok, layers: [{ image: 'a.png', factor: 0.5, z: 1 }] }, 4, 4)).toThrow(/unknown key/);
    expect(() => validateDepthArt({ ...ok, extra: 1 }, 4, 4)).toThrow(/unknown key/);
  });
});
