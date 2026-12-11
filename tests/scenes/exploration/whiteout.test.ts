/**
 * Playtest fix 4 (cs-r4-mech, CS-L184): Hrimfell's whiteout transition. The pure frames (whiteoutMotion.ts): clear at
 * 0, white at 1, snow rising and growing in between, deterministic and 15-bit; the arrival is the same frames reversed.
 * FieldTransition plays it out, loads the map under the white, and plays it in, with no black fade; a host without the
 * overlay fades as before. Every drift of the approach carries the effect.
 */
import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { FLAKES, SNOW_COLORS, WHITEOUT_FRAMES, whiteoutFrame, whiteoutT } from '../../../src/scenes/exploration/whiteout/whiteoutMotion.js';
import { transitionAnimation } from '../../../src/scenes/exploration/TransitionEffect.js';
import { FieldTransition, type FieldTransitionHost } from '../../../src/scenes/exploration/FieldTransition.js';
import type { MapData, MapTransition } from '../../../src/types/index.js';

describe('whiteout frames', () => {
  it('clear at 0, all white at 1, more snow as it thickens', () => {
    expect(whiteoutFrame(0, 1920, 1080)).toEqual({ veil: 0, flakes: [] });
    expect(whiteoutFrame(1, 1920, 1080).veil).toBe(1);
    const n = [0.1, 0.3, 0.5, 0.7].map((t) => whiteoutFrame(t, 1920, 1080).flakes.length);
    expect(n).toEqual([...n].sort((a, b) => a - b));
    expect(whiteoutFrame(0.7, 1920, 1080).flakes.length).toBe(FLAKES);
  });

  it('the snow blows up the screen, on the screen, and is deterministic', () => {
    const a = whiteoutFrame(0.2, 1920, 1080).flakes;
    const b = whiteoutFrame(0.25, 1920, 1080).flakes;
    const risen = a.filter((f, i) => b[i][1] < f[1]).length;
    expect(risen / a.length).toBeGreaterThan(0.8);
    for (const [x, y, s] of b) {
      expect(x).toBeGreaterThanOrEqual(0); expect(x).toBeLessThan(1920);
      expect(y).toBeGreaterThanOrEqual(-20); expect(y).toBeLessThan(1080 + 20);
      expect(Number.isInteger(x) && Number.isInteger(y) && Number.isInteger(s)).toBe(true);
    }
    expect(whiteoutFrame(0.25, 1920, 1080)).toEqual(whiteoutFrame(0.25, 1920, 1080));
    for (const c of SNOW_COLORS) for (const sh of [0, 8, 16]) expect(((c >> sh) & 0xff) % 8).toBe(0);
  });

  it('the arrival is the departure reversed', () => {
    for (let f = 0; f <= WHITEOUT_FRAMES; f++) expect(whiteoutT(f, 'in')).toBeCloseTo(whiteoutT(WHITEOUT_FRAMES - f, 'out'));
    expect(transitionAnimation({ effect: 'whiteout' })).toBe('whiteout');
  });
});

describe('FieldTransition with a whiteout', () => {
  const host = (whiteout?: FieldTransitionHost['whiteout']) => {
    const log: string[] = [];
    const player = { currentMode: { id: 'walking' }, setPosition: vi.fn() };
    const map = { id: 'm', entrances: { f1: [3, 4] } } as unknown as MapData;
    const h = {
      world: {}, walkingMode: {}, encounters: { stop: vi.fn(), start: vi.fn() },
      fade: { fadeOut: async () => { log.push('fadeOut'); }, fadeIn: async () => { log.push('fadeIn'); } },
      player: () => player, mapData: () => map, loadMap: async () => { log.push('load'); }, setPaused: vi.fn(),
      redraw: () => log.push('redraw'), whiteout,
    } as unknown as FieldTransitionHost;
    return { h, log };
  };
  const t: MapTransition = { x: 1, y: 1, targetMap: 'm', targetEntrance: 'f1', effect: 'whiteout' };

  it('plays out to white, loads under it, and plays back in; no black fade', async () => {
    const calls: string[] = [];
    const { h, log } = host({ play: async (d) => { calls.push(d); log.push(`white:${d}`); } });
    await new FieldTransition(h).run(t);
    expect(log).toEqual(['white:out', 'load', 'redraw', 'white:in']);
  });

  it('a host without the overlay fades as before', async () => {
    const { h, log } = host();
    await new FieldTransition(h).run(t);
    expect(log).toEqual(['fadeOut', 'load', 'redraw', 'fadeIn']);
  });

  it('every drift of the Hrimfell approach whites out; its world exit does not', () => {
    const src = parse(readFileSync('assets/maps/ai/wat-hrimfell-approach.yaml', 'utf-8')) as MapData;
    const drifts = src.transitions.filter((x) => x.targetMap !== 'overworld');
    expect(drifts.length).toBeGreaterThan(0);
    for (const d of drifts) expect(d.effect).toBe('whiteout');
    for (const d of src.transitions.filter((x) => x.targetMap === 'overworld')) expect(d.effect).toBeUndefined();
  });
});
