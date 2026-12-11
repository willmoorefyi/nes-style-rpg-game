/**
 * Playtest fix 2 (CS-L150): the depth layers' pure maths (depthMath.ts), the layer sprites (DepthLayers.ts) and their
 * place under a baked map's chunks (BakedMapRenderer).
 */
import { describe, expect, it } from 'vitest';
import { Texture, TilingSprite } from 'pixi.js';
import { depthInView, depthOffset, depthRectPx } from '../../src/rendering/depthMath.js';
import { DepthLayers } from '../../src/rendering/DepthLayers.js';
import { BakedMapRenderer } from '../../src/rendering/BakedMapRenderer.js';
import { TILE_SIZE } from '../../src/core/LayoutConstants.js';
import type { DepthArt, MapData } from '../../src/types/index.js';

const DEPTH: DepthArt = { rects: [[2, 3, 5, 4]], layers: [{ image: 'far.png', factor: 0.4 }, { image: 'mid.png', factor: 0.65 }] };

describe('depthMath', () => {
  it('a rect in world px', () => {
    expect(depthRectPx([2, 3, 5, 4], 96)).toEqual([192, 288, 384, 192]);
  });

  it('the offset is 0 when the camera is centred on the rect, and grows with (1 - factor) of the travel', () => {
    expect(depthOffset(500, 500, 0.4, 2)).toBe(0);
    expect(depthOffset(600, 500, 0.4, 2)).toBe(60);            // 100 x 0.6
    expect(depthOffset(400, 500, 0.4, 2)).toBe(-60);
    expect(depthOffset(600, 500, 0.65, 2)).toBe(36);           // 100 x 0.35 = 35 -> 17.5 art px -> 18 -> 36
  });

  it('snaps to whole art px and never returns -0', () => {
    for (let c = 0; c < 400; c += 7) {
      const o = depthOffset(c, 211, 0.4, 2);
      expect(Math.abs(o) % 2).toBe(0);
      expect(Object.is(o, -0)).toBe(false);
    }
  });

  it('a nearer layer moves further on screen than a deeper one (parallax): screen motion = factor x travel', () => {
    const screen = (cam: number, f: number): number => -cam + depthOffset(cam, 0, f, 1);
    const far = screen(100, 0.4) - screen(0, 0.4);
    const mid = screen(100, 0.65) - screen(0, 0.65);
    expect(far).toBe(-40);
    expect(mid).toBe(-65);
    expect(Math.abs(mid)).toBeGreaterThan(Math.abs(far));
    expect(Math.abs(far)).toBeLessThan(100);                   // the rock moves the whole 100
  });

  it('view overlap', () => {
    expect(depthInView([0, 0, 10, 10], [5, 5, 10, 10])).toBe(true);
    expect(depthInView([0, 0, 10, 10], [10, 0, 10, 10])).toBe(false);
  });
});

describe('DepthLayers', () => {
  it('one tiling sprite per rect and layer, far first; a missing layer is left out', () => {
    const d = new DepthLayers(DEPTH, [Texture.WHITE, Texture.WHITE], TILE_SIZE, 2);
    expect(d.count).toBe(2);
    const s = d.container.children as TilingSprite[];
    expect(s[0].position.x).toBe(2 * TILE_SIZE);
    expect(s[0].width).toBe(4 * TILE_SIZE);
    expect(s[0].tileScale.x).toBe(2);
    expect(new DepthLayers(DEPTH, [null, Texture.WHITE], TILE_SIZE, 2).count).toBe(1);
  });

  it('update moves each layer by its factor and hides rects out of view', () => {
    const d = new DepthLayers(DEPTH, [Texture.WHITE, Texture.WHITE], TILE_SIZE, 1);
    const [x, y, w, h] = depthRectPx(DEPTH.rects[0], TILE_SIZE);
    d.update([x + w / 2 - 50 + 100, y + h / 2 - 50, 100, 100]);
    const s = d.container.children as TilingSprite[];
    expect(s[0].tilePosition.x).toBe(60);
    expect(s[1].tilePosition.x).toBe(35);
    expect(s[0].tilePosition.y).toBe(0);
    d.update([100000, 100000, 100, 100]);
    expect(s.every((t) => !t.visible)).toBe(true);
  });
});

describe('BakedMapRenderer depth', () => {
  const map: MapData = {
    id: 'deep', width: 16, height: 16, layers: [], tilesets: [], collision: new Array(256).fill(0), npcs: [],
    transitions: [], art: { tile: 48, chunk: 16, below: ['b.png'], above: [null], depth: DEPTH },
  };

  it('draws the layers first, under the below chunks', () => {
    const r = new BakedMapRenderer(map, { below: [Texture.WHITE], above: [null], depth: [Texture.WHITE, Texture.WHITE] });
    const first = r.container.children[0];
    expect(first.children).toHaveLength(2);
    expect(first.children[0]).toBeInstanceOf(TilingSprite);
    expect(r.container.children).toHaveLength(2);              // the layers' container, then the chunk
  });

  it('no layer container without depth textures', () => {
    const r = new BakedMapRenderer(map, { below: [Texture.WHITE], above: [null] });
    expect(r.container.children).toHaveLength(1);
  });
});
