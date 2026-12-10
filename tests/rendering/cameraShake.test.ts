/**
 * Playtest fix 2026-12-09 (the Deepmine's blasts): the camera shake. The pure timing (`cameraShake.ts`) jolts by
 * whole pixels and dies away; the camera offsets only its container (its position, and so every screen mapping, is
 * unchanged) and settles back; a lever with `shake` asks the scene for it only when it acts.
 */
import { describe, expect, it } from 'vitest';
import { Container } from 'pixi.js';
import { Camera } from '../../src/rendering/Camera.js';
import { CameraShake, shakeOffset, SHAKE_DEFAULT_MS, SHAKE_DEFAULT_PX } from '../../src/rendering/cameraShake.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { FieldSites } from '../../src/scenes/exploration/FieldSites.js';
import { inspectOutcome } from '../../src/systems/fieldRulesSites.js';
import { validateMapData } from '../../src/core/schemaValidation.js';
import { createMapData } from '../helpers/testUtils.js';

describe('shakeOffset', () => {
  it('jolts by whole pixels within the amplitude, decaying, and is still outside the shake', () => {
    expect(shakeOffset(-1, 600, 12)).toEqual({ dx: 0, dy: 0 });
    expect(shakeOffset(600, 600, 12)).toEqual({ dx: 0, dy: 0 });
    const offs = Array.from({ length: 12 }, (_, i) => shakeOffset(i * 50, 600, 12));
    for (const o of offs) {
      expect(Number.isInteger(o.dx) && Number.isInteger(o.dy)).toBe(true);
      expect(Math.abs(o.dx) <= 12 && Math.abs(o.dy) <= 12).toBe(true);
    }
    expect(offs.some((o) => o.dx !== 0)).toBe(true);
    const size = (o: { dx: number; dy: number }) => Math.abs(o.dx) + Math.abs(o.dy);
    expect(size(offs[0])).toBeGreaterThan(size(offs[11]));
    expect(offs[0].dx * offs[1].dx).toBeLessThan(0);           // it alternates sides: no drift
  });

  it('a CameraShake runs out on its own', () => {
    const s = new CameraShake();
    s.begin(1000);
    expect(s.active).toBe(true);
    expect(s.offset(1000)).toEqual(shakeOffset(0, SHAKE_DEFAULT_MS, SHAKE_DEFAULT_PX));
    s.offset(1000 + SHAKE_DEFAULT_MS);
    expect(s.active).toBe(false);
  });
});

describe('Camera.shake', () => {
  it('moves the container only, then settles back to the camera position', () => {
    let now = 0;
    const c = new Container();
    const cam = new Camera(c, () => now);
    cam.setMapBounds(40, 40);
    cam.follow({ x: 1000, y: 1000 });
    cam.update();
    const home = { x: c.x, y: c.y, cx: cam.x, cy: cam.y };
    cam.shake(600);
    expect(cam.shaking).toBe(true);
    expect(c.x !== home.x || c.y !== home.y).toBe(true);
    expect({ cx: cam.x, cy: cam.y }).toEqual({ cx: home.cx, cy: home.cy });
    now = 700;
    cam.update();
    expect({ x: c.x, y: c.y }).toEqual({ x: home.x, y: home.y });
    expect(cam.shaking).toBe(false);
  });
});

describe('a lever with shake', () => {
  const map = createMapData({
    width: 3, height: 1, collision: [8, 8, 8],
    inspect: [{ x: 1, y: 0, text: ['Drill holes.'], setFlag: 'CS09_BLAST_X', once: true, shake: 600, onText: ['Boom.'] }],
  });

  it('shakes when it acts, never on a second look', () => {
    const flags = new GameFlags();
    const shakes: number[] = [];
    const sites = new FieldSites(() => flags, { shake: (ms) => shakes.push(ms) });
    sites.setMap(map);
    expect(inspectOutcome(map, { x: 1, y: 0 }, new Set())?.shake).toBe(600);
    expect(sites.inspect(1, 0)).toEqual(['Boom.']);
    expect(shakes).toEqual([600]);
    expect(sites.inspect(1, 0)).toEqual(['Drill holes.']);
    expect(shakes).toEqual([600]);
  });

  it('is validated: a lever field, in 1..2000 ms', () => {
    const bad = (cell: Record<string, unknown>) => () => validateMapData(createMapData({ width: 3, height: 1,
      collision: [8, 8, 8], inspect: [{ x: 1, y: 0, text: ['A.'], ...cell }] }));
    expect(bad({ setFlag: 'CS09_X', shake: 0 })).toThrow(/shake/);
    expect(bad({ shake: 300 })).toThrow(/only on a lever/);
  });
});
