/**
 * int-beacon (docs/CLASSIC_SITES_PLAN.md 3.1 M5; the Gloam's chute, user playtest 2026-12-09): the hero on a forced
 * path. A chute slide (`ride: slide`) runs faster than a cart, ignores the held direction and the collision, and
 * turns the hero along each step; a push (`keepFacing`) moves him back without turning him. Each cell is a real step
 * (a `playerMove`).
 */
import { describe, expect, it, vi } from 'vitest';
import { Texture } from 'pixi.js';
import { PlayerController } from '../../src/entities/PlayerController.js';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { InputManager } from '../../src/core/InputManager.js';
import { EventBus } from '../../src/core/EventBus.js';
import type { MapData } from '../../src/types/index.js';

// a 3x4 floor: the chute's cells (1,0), (1,1), (1,2) block walking (ride-only)
function map(): MapData {
  const collision = Array(12).fill(0);
  for (const i of [1, 4, 7]) collision[i] = 1;
  return { id: 'elf-t', width: 3, height: 4, layers: [collision.map(() => 1)], tilesets: ['t.png'], collision, npcs: [], transitions: [] };
}

function hero(x: number, y: number): { p: PlayerController; input: InputManager; moves: string[] } {
  const events = new EventBus();
  const moves: string[] = [];
  events.on('playerMove', (c: { x: number; y: number }) => moves.push(`${c.x},${c.y}`));
  const input = new InputManager();
  const p = new PlayerController({ startX: x, startY: y, texture: Texture.WHITE, collisionMap: new CollisionMap(map()), input, events, moveSpeed: 100 });
  return { p, input, moves };
}

/** Frames (dt 1) until the ride is over. */
function run(p: PlayerController): number {
  let n = 0;
  while (p.isMoving && n < 500) { p.update(1); n++; }
  return n;
}

const SLIDE = [{ x: 1, y: 0 }, { x: 1, y: 1 }, { x: 1, y: 2 }, { x: 0, y: 2 }, { x: 0, y: 3 }];

describe('the hero on a forced path', () => {
  it('a slide runs every cell in order over ride-only cells, with input held (a held key changes nothing)', () => {
    const { p, input, moves } = hero(0, 0);
    vi.spyOn(input, 'isPressed').mockImplementation((a) => a === 'up');
    p.ride(SLIDE, 'slide');
    expect(p.riding).toBe(true);
    run(p);
    expect(moves).toEqual(['1,0', '1,1', '1,2', '0,2', '0,3']);
    expect({ x: p.gridX, y: p.gridY }).toEqual({ x: 0, y: 3 });
    expect(p.riding).toBe(false);
    expect(p.direction).toBe('down');                     // turned along the last step
  });

  it('a slide is faster than a cart ride over the same cells', () => {
    const a = hero(0, 0), b = hero(0, 0);
    a.p.ride(SLIDE, 'slide');
    b.p.ride(SLIDE, 'cart');
    expect(run(a.p)).toBeLessThan(run(b.p));
  });

  it('a push keeps the hero facing up the chute while it moves him back to the landing', () => {
    const { p, moves } = hero(0, 2);
    p.face('down');
    p.ride([{ x: 0, y: 3 }], 'slide', true);
    run(p);
    expect(moves).toEqual(['0,3']);
    expect(p.direction).toBe('down');
    const q = hero(0, 2);
    q.p.face('up');
    q.p.ride([{ x: 0, y: 3 }], 'slide', true);
    run(q.p);
    expect(q.p.direction).toBe('up');                     // not turned toward the step
  });
});
