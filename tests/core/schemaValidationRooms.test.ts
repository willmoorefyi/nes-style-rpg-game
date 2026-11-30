/**
 * PT3-R1 (docs/PLAYTEST_PT3_PLAN.md R1): the `rooms` map key's validator. Rects on the map, doors on a rect's border
 * or the cell just outside it, doors walkable, rooms disjoint; the compiled `roof` box and the door art names.
 */
import { describe, it, expect } from 'vitest';
import { validateRooms } from '../../src/core/schemaValidationRooms.js';
import { validateMapData } from '../../src/core/schemaValidation.js';
import { createMapData } from '../helpers/testUtils.js';

const W = 10;
const H = 8;
/** Grass everywhere (0) but a wall (1) column at x 6. */
const collision = Array.from({ length: W * H }, (_, i) => (i % W === 6 ? 1 : 0));
const ok = { id: 'vault', rects: [[1, 1, 3, 2]], doors: [{ x: 2, y: 3 }] };
const check = (rooms: unknown) => () => validateRooms(rooms, W, H, collision);

describe('validateRooms', () => {
  it('accepts a room with a door below it, on its border, or a double door; and its compiled fields', () => {
    expect(check([ok])).not.toThrow();
    expect(check([{ ...ok, doors: [{ x: 3, y: 2 }] }])).not.toThrow();
    expect(check([{ ...ok, doors: [{ x: 0, y: 1 }, { x: 0, y: 2 }] }])).not.toThrow();
    expect(check([{ ...ok, roof: [1, 0, 3, 2], doors: [{ x: 2, y: 3, doorArt: { closed: 'door_iron', open: 'door_open' } }] }]))
      .not.toThrow();
    expect(check([ok, { id: 'b', rects: [[7, 1, 8, 2]], doors: [{ x: 7, y: 3 }] }])).not.toThrow();
  });

  it('refuses a non-array, a bad id, unknown keys and an empty room', () => {
    expect(check({})).toThrow(/expected array/);
    expect(check([{ ...ok, id: '' }])).toThrow(/id/);
    expect(check([{ ...ok, lock: 'mystic_key' }])).toThrow(/unknown key lock/);
    expect(check([{ ...ok, rects: [] }])).toThrow(/rects/);
    expect(check([{ ...ok, doors: [] }])).toThrow(/doors/);
    expect(check([{ ...ok, doors: [{ x: 2, y: 3, open: true }] }])).toThrow(/unknown key open/);
    expect(check([{ ...ok, doors: [{ x: 2, y: 3, doorArt: { closed: 'door_iron' } }] }])).toThrow(/doorArt/);
  });

  it('refuses a rect off the map or reversed', () => {
    expect(check([{ ...ok, rects: [[1, 1, 3, 9]] }])).toThrow(/off the 10x8 map/);
    expect(check([{ ...ok, rects: [[3, 1, 1, 2]] }])).toThrow(/x0 <= x1/);
  });

  it('refuses a door away from every rect (not on a border, not just outside), or inside a rect', () => {
    expect(check([{ ...ok, doors: [{ x: 5, y: 5 }] }])).toThrow(/border/);
    expect(check([{ ...ok, doors: [{ x: 4, y: 3 }] }])).toThrow(/border/);    // diagonal to the corner
    expect(check([{ ...ok, rects: [[1, 1, 5, 5]], doors: [{ x: 3, y: 3 }] }])).toThrow(/border/);
  });

  it('refuses a door on a cell that cannot be walked', () => {
    expect(check([{ id: 'w', rects: [[3, 1, 5, 2]], doors: [{ x: 6, y: 2 }] }])).toThrow(/walkable/);
  });

  it('refuses overlapping rooms and duplicate ids', () => {
    expect(check([ok, { id: 'b', rects: [[3, 2, 4, 2]], doors: [{ x: 4, y: 3 }] }])).toThrow(/overlap/);
    expect(check([ok, { id: 'b', rects: [[7, 1, 8, 2]], doors: [{ x: 2, y: 3 }] }])).toThrow(/overlap/);
    expect(check([ok, { ...ok, rects: [[7, 1, 8, 2]], doors: [{ x: 7, y: 3 }] }])).toThrow(/duplicate/);
  });

  it('refuses a bad roof box', () => {
    expect(check([{ ...ok, roof: [1, 0, 3] }])).toThrow(/roof/);
    expect(check([{ ...ok, roof: [1, 0, 30, 2] }])).toThrow(/roof/);
  });

  it('is wired into validateMapData', () => {
    const map = createMapData({ width: W, height: H, collision, rooms: [ok] as never });
    expect(() => validateMapData(map)).not.toThrow();
    expect(() => validateMapData({ ...map, rooms: [{ ...ok, doors: [{ x: 9, y: 7 }] }] })).toThrow(/border/);
  });
});
