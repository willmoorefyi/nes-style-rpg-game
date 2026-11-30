/**
 * PT3-R1 (docs/PLAYTEST_PT3_PLAN.md R1, Rev 2.1): rooms in the field. The pure room state (roomState.ts) and its
 * view (FieldRooms.ts): from outside the roof covers the room and hides what is inside it; from inside (the door cell
 * counts) the roof lifts and everything outside the room is black, its NPCs, chests and flames hidden; a load inside a
 * room shows the inside view at once; a door shows its open art while someone stands in it.
 */
import { describe, it, expect, vi } from 'vitest';
import { Container, Sprite, Texture } from 'pixi.js';
import { roomAt, sameRegion, shownCells, roomView } from '../../../src/scenes/exploration/roomState.js';
import { FieldRooms } from '../../../src/scenes/exploration/FieldRooms.js';
import { FieldAmbient } from '../../../src/scenes/exploration/FieldAmbient.js';
import { aboveZIndex } from '../../../src/rendering/BakedMapRenderer.js';
import { TILE_SIZE } from '../../../src/core/LayoutConstants.js';
import type { RoomDef } from '../../../src/types/index.js';
import { createMapData } from '../../helpers/testUtils.js';

/**
 * 12x10: wall everywhere but the vault's floor [2, 2, 5, 3], its door (3, 4) and the corridor row y 5 (x 1-10).
 *   y 0-1: the vault's back wall (wall top and face) over its columns.
 */
const W = 12;
const H = 10;
const floor = new Set<string>();
for (let x = 2; x <= 5; x++) for (let y = 2; y <= 3; y++) floor.add(`${x},${y}`);
floor.add('3,4');
for (let x = 1; x <= 10; x++) floor.add(`${x},5`);
const walkable = (x: number, y: number) => floor.has(`${x},${y}`);
const collision = Array.from({ length: W * H }, (_, i) => (walkable(i % W, Math.floor(i / W)) ? 4 : 1));
const vault: RoomDef = { id: 'vault', rects: [[2, 2, 5, 3]], doors: [{ x: 3, y: 4, doorArt: { closed: 'door_iron', open: 'door_open' } }],
  roof: [2, 0, 5, 3] };
const rooms = [vault];
const map = () => createMapData({ id: 'room-test', width: W, height: H, collision, rooms,
  art: { tile: 48, chunk: 16, below: ['b.png'], above: [null], roofs: { vault: 'roof_vault.png' },
    doors: { door_iron: 'door_iron.png', door_open: 'door_open.png' } } });
const textures = () => ({ roofs: { vault: Texture.WHITE }, doors: { door_iron: Texture.WHITE, door_open: Texture.EMPTY } });
const actor = (x: number, y: number) => ({ tileX: x, tileY: y, sprite: new Sprite(Texture.WHITE) });

describe('roomState (pure)', () => {
  it('a cell is in a room on its rects or its doors; elsewhere in none', () => {
    expect(roomAt(rooms, { x: 2, y: 2 })?.id).toBe('vault');
    expect(roomAt(rooms, { x: 3, y: 4 })?.id).toBe('vault');           // the door cell counts as inside
    expect(roomAt(rooms, { x: 3, y: 5 })).toBeNull();
    expect(roomAt(undefined, { x: 2, y: 2 })).toBeNull();
    expect(sameRegion(rooms, { x: 5, y: 3 }, { x: 3, y: 4 })).toBe(true);
    expect(sameRegion(rooms, { x: 3, y: 5 }, { x: 9, y: 5 })).toBe(true);   // both outside
    expect(sameRegion(rooms, { x: 3, y: 5 }, { x: 3, y: 4 })).toBe(false);
  });

  it('the inside view shows the room, its doors, its walls round it and its back wall; never the corridor', () => {
    const shown = shownCells(vault, W, H, walkable);
    const has = (x: number, y: number) => shown.has(y * W + x);
    for (const [x, y] of [[2, 2], [5, 3], [3, 4], [1, 1], [6, 4], [2, 0], [5, 0], [1, 2], [6, 3], [2, 4], [4, 4]]) {
      expect(has(x, y), `${x},${y}`).toBe(true);
    }
    for (const [x, y] of [[3, 5], [2, 5], [4, 5], [9, 5], [9, 2], [0, 9]]) expect(has(x, y), `${x},${y}`).toBe(false);
  });

  it('roomView: outside, every roof shows; inside, its roof lifts; doors open under their occupants', () => {
    expect(roomView(rooms, { x: 3, y: 5 }, [])).toEqual({ inside: null, roofs: { vault: true }, openDoors: [] });
    expect(roomView(rooms, { x: 3, y: 4 }, [{ x: 3, y: 4 }])).toEqual({ inside: 'vault', roofs: { vault: false },
      openDoors: ['3,4'] });
    expect(roomView(rooms, { x: 2, y: 2 }, [{ x: 9, y: 5 }]).openDoors).toEqual([]);
  });
});

describe('FieldRooms (the view)', () => {
  const setup = (here = { x: 3, y: 5 }) => {
    const world = new Container();
    const ambient = { setHidden: vi.fn() };
    const rooms = new FieldRooms();
    rooms.setMap(map(), world, textures(), walkable, ambient);
    const chest = actor(2, 2);
    const guard = actor(9, 5);
    rooms.update(here, [here], [chest, guard]);
    return { world, ambient, rooms, chest, guard };
  };

  it('outside: the roof is drawn over the room, above the characters and under the above layer; no mask', () => {
    const { rooms, world } = setup();
    expect(rooms.inside).toBeNull();
    expect(rooms.roofVisible('vault')).toBe(true);
    expect(rooms.maskVisible).toBe(false);
    const roof = rooms.roofSprite('vault')!;
    expect(world.children).toContain(roof);
    expect(roof.x).toBe(2 * TILE_SIZE);
    expect(roof.y).toBe(0);
    expect(roof.zIndex).toBeLessThan(aboveZIndex(map()));
    expect(roof.zIndex).toBeGreaterThan((H + 1) * TILE_SIZE);                 // over any character's feet
  });

  it('outside: the roof hides what is inside the room (its chest), the outside NPCs show (Rev 2.1)', () => {
    const { chest, guard, ambient } = setup();
    expect(chest.sprite.visible).toBe(false);
    expect(guard.sprite.visible).toBe(true);
    const hidden = ambient.setHidden.mock.calls.slice(-1)[0][0] as (x: number, y: number) => boolean;
    expect(hidden(2, 2)).toBe(true);                  // a flame inside the room is hidden from outside
    expect(hidden(9, 5)).toBe(false);
  });

  it('inside (on the door cell): the roof lifts, the mask blacks out the outside, outside NPCs and flames hide', () => {
    const { rooms, chest, guard, ambient } = setup({ x: 3, y: 4 });
    expect(rooms.inside).toBe('vault');
    expect(rooms.roofVisible('vault')).toBe(false);
    expect(rooms.maskVisible).toBe(true);
    expect(rooms.masked(3, 5)).toBe(true);
    expect(rooms.masked(9, 5)).toBe(true);
    expect(rooms.masked(2, 2)).toBe(false);
    expect(rooms.masked(2, 0)).toBe(false);           // the room's own back wall
    expect(rooms.maskZIndex).toBeGreaterThan(aboveZIndex(map()));
    expect(chest.sprite.visible).toBe(true);
    expect(guard.sprite.visible).toBe(false);
    const hidden = ambient.setHidden.mock.calls.slice(-1)[0][0] as (x: number, y: number) => boolean;
    expect(hidden(9, 5)).toBe(true);
    expect(hidden(4, 3)).toBe(false);
  });

  it('walking back out restores the outside view', () => {
    const { rooms, chest, guard } = setup({ x: 2, y: 2 });
    rooms.update({ x: 3, y: 5 }, [{ x: 3, y: 5 }], [chest, guard]);
    expect(rooms.inside).toBeNull();
    expect(rooms.roofVisible('vault')).toBe(true);
    expect(rooms.maskVisible).toBe(false);
    expect(guard.sprite.visible).toBe(true);
    expect(chest.sprite.visible).toBe(false);
  });

  it('a load inside a room shows the inside view on the first update', () => {
    const { rooms } = setup({ x: 4, y: 3 });
    expect(rooms.inside).toBe('vault');
    expect(rooms.maskVisible).toBe(true);
  });

  it('the door shows its closed art, and its open art while the hero (or an NPC) stands in it', () => {
    const { rooms, chest, guard } = setup();
    expect(rooms.doorState(3, 4)).toBe('closed');
    expect(rooms.doorSprite(3, 4)!.texture).toBe(Texture.WHITE);
    rooms.update({ x: 3, y: 4 }, [{ x: 3, y: 4 }], [chest, guard]);
    expect(rooms.doorState(3, 4)).toBe('open');
    expect(rooms.doorSprite(3, 4)!.texture).toBe(Texture.EMPTY);
    rooms.update({ x: 2, y: 3 }, [{ x: 2, y: 3 }], [chest, actor(3, 4)]);
    expect(rooms.doorState(3, 4)).toBe('open');
    rooms.update({ x: 2, y: 3 }, [{ x: 2, y: 3 }], [chest]);
    expect(rooms.doorState(3, 4)).toBe('closed');
  });

  it('a map without rooms draws nothing and hides nothing; clear() empties it', () => {
    const world = new Container();
    const r = new FieldRooms();
    r.setMap(createMapData(), world, null, () => true);
    const a = actor(1, 1);
    r.update({ x: 0, y: 0 }, [], [a]);
    expect(world.children.length).toBe(0);
    expect(a.sprite.visible).toBe(true);
    const s = setup();
    s.rooms.clear();
    expect(s.world.children.length).toBe(0);
  });
});

describe('FieldAmbient.setHidden', () => {
  it('hides the effects on the cells it is told to', () => {
    const world = new Container();
    const amb = new FieldAmbient();
    amb.setMap(createMapData({ width: 8, height: 8, ambient: [{ kind: 'smoke', x: 2, y: 2 }, { kind: 'smoke', x: 5, y: 5 }] }), world);
    amb.setHidden((x) => x === 2);
    expect(amb.sources.map((s) => s.root.visible)).toEqual([false, true]);
    amb.setHidden(null);
    expect(amb.sources.map((s) => s.root.visible)).toEqual([true, true]);
  });
});
