/**
 * Classic pass T0 (CS-L205): the teleport pad's `effect: warp`. The pure frames (warpMotion.ts): nothing at 0, a
 * pillar of light and a veil at 1, sparks spiralling in, deterministic, 15-bit, whole px; the arrival is the same
 * frames reversed. FieldTransition plays it out, loads the map under the light, and plays it in; a host without the
 * overlay fades as before. The schema accepts the effect.
 */
import { describe, expect, it, vi } from 'vitest';
import { SPARKS, WARP_COLORS, WARP_FRAMES, warpFrame, warpT } from '../../../src/scenes/exploration/warp/warpMotion.js';
import { transitionAnimation } from '../../../src/scenes/exploration/TransitionEffect.js';
import { FieldTransition, type FieldTransitionHost } from '../../../src/scenes/exploration/FieldTransition.js';
import { WarpOverlay } from '../../../src/scenes/exploration/warp/WarpOverlay.js';
import type { MapData, MapTransition } from '../../../src/types/index.js';

describe('warp frames', () => {
  it('nothing at 0, a full pillar and veil at 1, more sparks as it builds', () => {
    const f0 = warpFrame(0, 960, 540, 1080);
    expect(f0.pillar[4]).toBe(0); expect(f0.core[4]).toBe(0); expect(f0.veil).toBe(0); expect(f0.sparks).toEqual([]);
    const f1 = warpFrame(1, 960, 540, 1080);
    expect(f1.veil).toBeCloseTo(0.85); expect(f1.core[4]).toBe(1);
    expect(f1.pillar[1]).toBeLessThanOrEqual(0);              // the pillar reaches the screen's top
    const n = [0.1, 0.2, 0.3, 0.4].map((t) => warpFrame(t, 960, 540, 1080).sparks.length);
    expect(n).toEqual([...n].sort((a, b) => a - b));
    expect(warpFrame(0.6, 960, 540, 1080).sparks.length).toBe(SPARKS);
  });

  it('centred on the hero, sparks spiral in, whole px, deterministic, 15-bit', () => {
    const at = warpFrame(0.5, 400, 700, 1080);
    expect(at.pillar[0] + at.pillar[2] / 2).toBe(400);
    const r = (t: number) => {
      const s = warpFrame(t, 400, 700, 1080).sparks;
      return s.reduce((a, [x]) => a + Math.abs(x - 400), 0) / s.length;
    };
    expect(r(0.8)).toBeLessThan(r(0.6));
    for (const [x, y, s, c] of at.sparks) {
      expect(Number.isInteger(x) && Number.isInteger(y) && Number.isInteger(s)).toBe(true);
      expect(y).toBeGreaterThanOrEqual(0); expect(y).toBeLessThanOrEqual(1080);
      expect(c === 1 || c === 2).toBe(true);
    }
    expect(warpFrame(0.5, 400, 700, 1080)).toEqual(at);
    for (const c of WARP_COLORS) for (const sh of [0, 8, 16]) expect(((c >> sh) & 0xff) % 8).toBe(0);
  });

  it('the arrival is the departure reversed; the effect maps to the warp', () => {
    for (let f = 0; f <= WARP_FRAMES; f++) expect(warpT(f, 'in')).toBeCloseTo(warpT(WARP_FRAMES - f, 'out'));
    expect(transitionAnimation({ effect: 'warp' })).toBe('warp');
  });

  it('the overlay plays every frame and ends clear going in', async () => {
    let frames = 0;
    const o = new WarpOverlay(() => ({ x: 100, y: 200 }), async () => { frames++; });
    await o.play('out');
    expect(o.view.visible).toBe(true);
    await o.play('in');
    expect(o.view.visible).toBe(false);
    expect(frames).toBe(2 * (WARP_FRAMES + 1));
    o.destroy();
  });
});

describe('FieldTransition with a warp', () => {
  const host = (warp?: FieldTransitionHost['warp']) => {
    const log: string[] = [];
    const player = { currentMode: { id: 'walking' }, setPosition: vi.fn() };
    const map = { id: 'm', entrances: { pad: [3, 4] } } as unknown as MapData;
    const h = {
      world: {}, walkingMode: {}, encounters: { stop: vi.fn(), start: vi.fn() },
      fade: { fadeOut: async () => { log.push('fadeOut'); }, fadeIn: async () => { log.push('fadeIn'); } },
      player: () => player, mapData: () => map, loadMap: async () => { log.push('load'); }, setPaused: vi.fn(),
      redraw: () => log.push('redraw'), warp,
    } as unknown as FieldTransitionHost;
    return { h, log };
  };
  const t: MapTransition = { x: 1, y: 1, targetMap: 'm', targetEntrance: 'pad', effect: 'warp' };

  it('plays out into light, loads under it, and plays back in; no black fade', async () => {
    const { h, log } = host({ play: async (d) => { log.push(`warp:${d}`); } });
    await new FieldTransition(h).run(t);
    expect(log).toEqual(['warp:out', 'load', 'redraw', 'warp:in']);
  });

  it('a host without the overlay fades as before', async () => {
    const { h, log } = host();
    await new FieldTransition(h).run(t);
    expect(log).toEqual(['fadeOut', 'load', 'redraw', 'fadeIn']);
  });
});
