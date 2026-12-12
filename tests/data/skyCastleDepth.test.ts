/**
 * Classic playtest fix 2026-12-12 (CS-L352): the Sky Castle's open sky is void over three cloud layers (parallax)
 * instead of a flat sky texture. On 1F, 2F and 5F the compiled map carries a valid `art.depth` (far, mid, near on disk,
 * deeper slower), the source has no `~` sky left, every void cell is inside a depth rect and clear in the below chunks
 * away from its rim, every other cell is opaque, and nothing a player uses (an entrance, a transition, an NPC or chest,
 * an inspect cell) stands on the void. 3F and 4F have no open sky and no depth.
 */
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { readPngAlpha } from '../helpers/pngAlpha.js';
import { validateDepthArt } from '../../src/core/schemaValidationDepth.js';
import type { DepthArt } from '../../src/types/index.js';

const LAYERS = ['far', 'mid', 'near'].map((l) => `assets/sprites/depth/skycastle_${l}.png`);

describe.each(['sky-castle-1f', 'sky-castle-2f', 'sky-castle-5f'])('%s: the cloud sea under the open sky', (id) => {
  const map = parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf8'));
  const src = parse(readFileSync(`assets-src/maps/${id}.yaml`, 'utf8'));
  const rows: string[] = (src.ground as string).trimEnd().split('\n');
  const depth = map.art.depth as DepthArt;
  const void_ = (x: number, y: number): boolean => rows[y]?.[x] === 'x';
  const inRect = (x: number, y: number): boolean =>
    depth.rects.some(([a, b, c, d]) => a <= x && x <= c && b <= y && y <= d);
  const pngs = new Map<number, ReturnType<typeof readPngAlpha>>();
  const alphaAt = (x: number, y: number): number => {
    const { tile, chunk } = map.art;
    const i = Math.floor(y / chunk) * Math.ceil(map.width / chunk) + Math.floor(x / chunk);
    const png = pngs.get(i) ?? readPngAlpha(map.art.below[i]);
    pngs.set(i, png);
    return png.alpha[((y % chunk) * tile + tile / 2) * png.width + (x % chunk) * tile + tile / 2];
  };

  it('art.depth is valid: the three cloud layers on disk, far to near, each faster', () => {
    expect(() => validateDepthArt(depth, map.width, map.height)).not.toThrow();
    expect(depth.layers.map((l) => l.image)).toEqual(LAYERS);
    for (let i = 1; i < depth.layers.length; i++) expect(depth.layers[i].factor).toBeGreaterThan(depth.layers[i - 1].factor);
    for (const l of depth.layers) expect(existsSync(l.image)).toBe(true);
  });

  it('no `~` sky is left in the source; the void is clear away from its rim and every other cell opaque', () => {
    expect(rows.join('').includes('~')).toBe(false);
    let clear = 0;
    for (let y = 1; y < map.height - 1; y++) {
      for (let x = 1; x < map.width - 1; x++) {
        if (!void_(x, y)) { expect(alphaAt(x, y), `${x},${y}`).toBe(255); continue; }
        expect(inRect(x, y), `${x},${y}`).toBe(true);
        let deep = true;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) deep &&= void_(x + dx, y + dy);
        if (!deep) continue;
        expect(alphaAt(x, y), `${x},${y}`).toBe(0);
        clear++;
      }
    }
    expect(clear).toBeGreaterThan(3);                        // 5F's rent is small: 5 deep void cells
  });

  it('no entrance, transition, NPC, chest or inspect cell stands on the void', () => {
    const cells: [string, number, number][] = [
      ...Object.entries((map.entrances ?? {}) as Record<string, { x: number; y: number }>).map(([k, e]) => [`entrance ${k}`, e.x, e.y] as [string, number, number]),
      ...((map.transitions ?? []) as { x: number; y: number }[]).map((t) => ['transition', t.x, t.y] as [string, number, number]),
      ...((map.npcs ?? []) as { id: string; x: number; y: number }[]).map((n) => [n.id, n.x, n.y] as [string, number, number]),
      ...((map.inspect ?? []) as { x: number; y: number }[]).map((c) => ['inspect', c.x, c.y] as [string, number, number]),
    ];
    for (const [what, x, y] of cells) expect(void_(x, y), `${what} at ${x},${y}`).toBe(false);
  });
});

describe('the cloud layers', () => {
  it('the far layer is opaque; mid and near are binary alpha and mostly clear (near the sparsest)', () => {
    const [far, mid, near] = LAYERS.map((p) => readPngAlpha(p).alpha);
    expect(far.every((a) => a === 255)).toBe(true);
    const clear = (a: ArrayLike<number>) => Array.from(a).filter((v) => v === 0).length / a.length;
    for (const a of [mid, near]) expect(Array.from(a).every((v) => v === 0 || v === 255)).toBe(true);
    expect(clear(mid)).toBeGreaterThan(0.5);
    expect(clear(near)).toBeGreaterThan(clear(mid));
  });

  it('3F and 4F have no open sky and no depth', () => {
    for (const id of ['sky-castle-3f', 'sky-castle-4f']) {
      expect(parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf8')).art.depth).toBeUndefined();
    }
  });
});
