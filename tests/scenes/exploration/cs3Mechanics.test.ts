/**
 * @vitest-environment jsdom
 */
/**
 * CS-3-M (docs/CLASSIC_SITES_PLAN.md 9.4, the wave's engine work): the scene side of the EARTH mechanics.
 * - M5: a step onto a parked cart boards it; the hero rolls every rail cell (a rail-only cell too) with input held,
 *   ends on the line's last cell, and a ride's end is FieldSites' (the scene skips its own step rules there).
 * - The gaze: a flagged hazard hurts only while its warden's eyes are open (real time), with its line the first time.
 * - M6: the shimmer follows the water level (a drained basin's cells stop shimmering, a flooded one's start).
 * - The rot mist drifts while its bank's flag is unset, and stops once the font clears it.
 */
import { describe, expect, it } from 'vitest';
import { Texture } from 'pixi.js';
import { PlayerController } from '../../../src/entities/PlayerController.js';
import { CollisionMap } from '../../../src/rendering/CollisionMap.js';
import { InputManager } from '../../../src/core/InputManager.js';
import { EventBus } from '../../../src/core/EventBus.js';
import { GameFlags } from '../../../src/core/GameFlags.js';
import { FieldSites } from '../../../src/scenes/exploration/FieldSites.js';
import { WaterShimmer } from '../../../src/scenes/exploration/water/WaterShimmer.js';
import { wetCells } from '../../../src/scenes/exploration/water/waterMotion.js';
import { MistDrift } from '../../../src/scenes/exploration/mist/MistDrift.js';
import { mistPixels, MIST_FRAMES } from '../../../src/scenes/exploration/mist/mistMotion.js';
import type { MapData, MapWater } from '../../../src/types/index.js';
import { compiled } from '../../helpers/sitesRepo.js';

// a 6x3 floor; (2,1) and (3,1) block walking (the Gap); a line boards at (1,1) and rides to (4,1)
function map(extra: Partial<MapData> = {}): MapData {
  const collision = Array(18).fill(0);
  collision[1 * 6 + 2] = 1;
  collision[1 * 6 + 3] = 1;
  return { id: 'ert-t', width: 6, height: 3, layers: [collision.map(() => 1)], tilesets: ['t.png'], collision, npcs: [],
    transitions: [], conveyors: [{ id: 'trestle', path: [[1, 1], [2, 1], [3, 1], [4, 1]], ride: 'cart' }], ...extra };
}

function hero(m: MapData): { p: PlayerController; moves: Array<{ x: number; y: number }> } {
  const events = new EventBus();
  const moves: Array<{ x: number; y: number }> = [];
  events.on('playerMove', (c: { x: number; y: number }) => moves.push(c));
  const p = new PlayerController({ startX: 1, startY: 1, texture: Texture.WHITE, collisionMap: new CollisionMap(m),
    input: new InputManager(), events, moveSpeed: 100 });
  return { p, moves };
}

describe('M5: the ride in the field', () => {
  it('a step onto the cart rolls the hero over the rail-only cells to the line\'s end, then the ride is done', () => {
    const m = map();
    const { p, moves } = hero(m);
    const flags = new GameFlags();
    const sites = new FieldSites(() => flags, { player: () => p });
    sites.setMap(m);
    expect(sites.afterStep(1, 1)).toEqual([]);           // the boarding step's rules (no line to show)
    expect(sites.riding && p.riding).toBe(true);
    for (let i = 0; i < 60 && p.isMoving; i++) p.update(1);
    expect({ x: p.gridX, y: p.gridY }).toEqual({ x: 4, y: 1 });
    expect(moves).toEqual([{ x: 2, y: 1 }, { x: 3, y: 1 }, { x: 4, y: 1 }]);
    expect(p.riding).toBe(false);
    expect(sites.rideDone()).toBe(true);                  // the scene skips its step rules at the ride's end
    expect(sites.rideDone()).toBe(false);
  });

  it('a ride\'s transition is taken at its end (the incline)', () => {
    const m = map({ transitions: [{ x: 3, y: 1, targetMap: 'ert-t-b2', targetEntrance: 'foot' }] });
    const { p } = hero(m);
    const taken: string[] = [];
    const sites = new FieldSites(() => new GameFlags(), { player: () => p, transition: (t) => taken.push(t.targetMap) });
    sites.setMap(m);
    sites.afterStep(1, 1);
    for (let i = 0; i < 60 && p.isMoving; i++) p.update(1);
    expect({ x: p.gridX, y: p.gridY }).toEqual({ x: 3, y: 1 });
    sites.rideDone();
    expect(taken).toEqual(['ert-t-b2']);
  });

  it('a line whose flag is not held does not board', () => {
    const m = map({ conveyors: [{ id: 'left', path: [[1, 1], [2, 1]], requiredFlag: 'CS99_POINTS' }] });
    const { p } = hero(m);
    const sites = new FieldSites(() => new GameFlags(), { player: () => p });
    sites.setMap(m);
    sites.afterStep(1, 1);
    expect(p.riding).toBe(false);
  });
});

describe('M5: the Gloam\'s chute (int-beacon, user playtest 2026-12-09)', () => {
  const b1 = compiled('elf-gloam-b1');
  const at = (p: PlayerController): { x: number; y: number } => ({ x: p.gridX, y: p.gridY });
  function onB1(x: number, y: number): { p: PlayerController; sites: FieldSites; said: string[][]; moves: string[] } {
    const events = new EventBus();
    const moves: string[] = [];
    events.on('playerMove', (c: { x: number; y: number }) => moves.push(`${c.x},${c.y}`));
    const p = new PlayerController({ startX: x, startY: y, texture: Texture.WHITE, collisionMap: new CollisionMap(b1),
      input: new InputManager(), events, moveSpeed: 100 });
    const said: string[][] = [];
    const sites = new FieldSites(() => new GameFlags(), { player: () => p, say: (l) => said.push(l) });
    sites.setMap(b1);
    return { p, sites, said, moves };
  }

  it('a step onto the head slides the hero down the whole chute to the landing below the lip, every cell a step', () => {
    const [head] = b1.conveyors!.find((c) => c.id === 'gaolers_chute')!.path;
    const { p, sites, said, moves } = onB1(head[0], head[1]);
    sites.afterStep(head[0], head[1]);
    expect(sites.riding && p.riding).toBe(true);
    for (let i = 0; i < 2000 && p.isMoving; i++) p.update(1);
    expect(at(p)).toEqual({ x: b1.entrances!.from_gallery[0], y: b1.entrances!.from_gallery[1] });
    expect(moves.length).toBe(51);                        // 50 chute cells and the lip, then the landing
    expect(sites.rideDone()).toBe(true);
    expect(said).toEqual([]);                              // the slide has no line
  });

  it('a step onto the lip from the passage pushes the hero straight back, facing the chute; the line once a map load', () => {
    const [lip, landing] = b1.conveyors!.find((c) => c.id === 'chute_lip_push')!.path;
    const { p, sites, said } = onB1(lip[0], lip[1]);
    for (let n = 0; n < 2; n++) {
      p.face('right');
      sites.afterStep(lip[0], lip[1]);
      for (let i = 0; i < 200 && p.isMoving; i++) p.update(1);
      expect(at(p)).toEqual({ x: landing[0], y: landing[1] });
      expect(p.direction).toBe('right');
      sites.rideDone();
      p.setPosition(lip[0], lip[1]);
    }
    expect(said).toEqual([['The chute is too steep and slick to climb.']]);
    sites.setMap(b1);                                      // a new map load: the line again
    sites.afterStep(lip[0], lip[1]);
    for (let i = 0; i < 200 && p.isMoving; i++) p.update(1);
    sites.rideDone();
    expect(said.length).toBe(2);
  });
});

describe('the gaze on real time', () => {
  it('a step in the lane hurts only while the eyes are open; its line shows once a map load', () => {
    let now = 0;
    const hurt: number[] = [];
    const m = map({ conveyors: undefined, hazards: [{ id: 'lane', rects: [[0, 0, 5, 0]], damage: 24, requiredFlag: 'CS99_GAZE' }],
      blinks: [{ flag: 'CS99_GAZE', eyesFlag: 'CS99_EYES', openMs: 2000, shutMs: 2500, warnMs: 500, phaseMs: 0,
        text: ['The warden\'s eyes burn into you.'] }] });
    const sites = new FieldSites(() => new GameFlags(), { hurt: (d) => hurt.push(d), now: () => now });
    sites.setMap(m);
    expect(sites.afterStep(1, 0)).toEqual([]);            // shut
    expect(sites.has('CS99_GAZE')).toBe(false);
    now = 3000;
    expect(sites.has('CS99_GAZE') && sites.has('CS99_EYES')).toBe(true);
    expect(sites.afterStep(2, 0)).toEqual(['The warden\'s eyes burn into you.']);
    expect(sites.afterStep(3, 0)).toEqual([]);            // the line once
    expect(sites.afterStep(3, 1)).toEqual([]);            // cover: outside the rect
    expect(hurt).toEqual([24, 24]);
    now = 4600;
    sites.afterStep(4, 0);
    expect(hurt).toEqual([24, 24]);
  });
});

describe('M6: the shimmer follows the water level', () => {
  const water: MapWater = { rows: [[0, 0, 3]], ripple: 0x8cb5c6, glint: 0xf7f7f7,
    patches: [{ flag: 'CS99_DRAIN', rows: [[0, 0, 1]], wet: false }, { flag: 'CS99_FLOOD', rows: [[1, 0, 2]], wet: true }] };

  it('a dry patch stops its cells, a wet one starts them', () => {
    expect(wetCells(water, () => false).size).toBe(4);
    expect([...wetCells(water, (f) => f === 'CS99_DRAIN')].sort()).toEqual(['2,0', '3,0']);
    expect(wetCells(water, (f) => f === 'CS99_FLOOD').size).toBe(7);
  });

  it('the shimmer draws only the wet cells', () => {
    const w = new WaterShimmer(water, 96);
    w.follow(() => false);
    expect(w.wetCount).toBe(4);
    w.follow((f) => f === 'CS99_DRAIN');
    expect(w.wetCount).toBe(2);
    w.follow((f) => f === 'CS99_FLOOD');
    expect(w.wetCount).toBe(7);
    w.destroy();
  });
});

describe('the rot mist drifts', () => {
  it('its wisps move a px a frame, dithered, and the loop closes', () => {
    const a = mistPixels(0, 0), b = mistPixels(0, 1);
    expect(a.length).toBeGreaterThan(40);
    expect(a).not.toEqual(b);
    expect(mistPixels(0, MIST_FRAMES)).toEqual(a);
    for (const [x, y] of a) expect((x + y) & 1).toBe(0);
  });

  it('a bank drifts while its flag is unset', () => {
    const d = new MistDrift([{ flag: 'CS99_FONT', rows: [[0, 0, 2]], colors: [0x9cad8c, 0x6b7b63] }], 96);
    d.follow(() => false);
    expect(d.visibleCount).toBe(3);
    d.follow(() => true);
    expect(d.visibleCount).toBe(0);
    d.destroy();
  });
});
