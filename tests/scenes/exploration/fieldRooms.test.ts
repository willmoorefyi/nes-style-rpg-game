/**
 * PT3-R1 (docs/PLAYTEST_PT3_PLAN.md R1, Rev 2.1): rooms in the field. The pure room state (roomState.ts) and its
 * view (FieldRooms.ts): from outside the roof covers the room and hides what is inside it; from inside (the door cell
 * counts) the roof lifts and everything outside the room is black, its NPCs, chests and flames hidden; a load inside a
 * room shows the inside view at once; a door shows its open art while someone stands in it.
 */
import { describe, it, expect, vi } from 'vitest';
import { Container, Sprite, Texture } from 'pixi.js';
import { roomAt, sameRegion, shownCells, roomView, withExits } from '../../../src/scenes/exploration/roomState.js';
import { FieldRooms } from '../../../src/scenes/exploration/FieldRooms.js';
import { FieldAmbient } from '../../../src/scenes/exploration/FieldAmbient.js';
import { aboveZIndex } from '../../../src/rendering/BakedMapRenderer.js';
import { TILE_SIZE } from '../../../src/core/LayoutConstants.js';
import type { RoomDef } from '../../../src/types/index.js';
import { createMapData } from '../../helpers/testUtils.js';
import { readFileSync, readdirSync } from 'node:fs';
import { parse } from 'yaml';
import { CollisionMap } from '../../../src/rendering/CollisionMap.js';
import type { MapData } from '../../../src/types/index.js';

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

describe('FieldRooms: the mask covers everything but the room (integrator review, R-D2)', () => {
  const VIEW = { w: 20, h: 11 };                        // the 2x field view in cells (AGENTS.md: 20x11)
  const inRoom = (r: RoomDef, x: number, y: number) => roomAt([r], { x, y })?.id === r.id;

  it('inside: every cell of the view not in the room\'s rects / doors is masked or an unwalkable wall cell the view shows, out to the view\'s edges and past the map (the margin)', () => {
    const world = new Container();
    const fr = new FieldRooms();
    fr.setMap(map(), world, textures(), walkable, { setHidden: vi.fn() });
    fr.update({ x: 3, y: 3 }, [{ x: 3, y: 3 }], []);
    const shown = shownCells(vault, W, H, walkable);
    for (let y = 3 - VIEW.h; y <= 3 + VIEW.h; y++) {
      for (let x = 3 - VIEW.w; x <= 3 + VIEW.w; x++) {
        const onMap = x >= 0 && y >= 0 && x < W && y < H;
        if (!onMap) continue;
        if (walkable(x, y) && !inRoom(vault, x, y)) expect(fr.masked(x, y), `${x},${y}`).toBe(true);
        expect(fr.masked(x, y), `${x},${y}`).toBe(!shown.has(y * W + x));
      }
    }
    // past the map: the mask's margin reaches beyond half a view on every side
    const g = world.children.find((c) => c.zIndex === fr.maskZIndex && c.visible)!;
    const b = g.getLocalBounds();
    expect(b.x).toBeLessThanOrEqual(-VIEW.w * TILE_SIZE);
    expect(b.y).toBeLessThanOrEqual(-VIEW.h * TILE_SIZE);
    expect(b.x + b.width).toBeGreaterThanOrEqual((W + VIEW.w) * TILE_SIZE);
    expect(b.y + b.height).toBeGreaterThanOrEqual((H + VIEW.h) * TILE_SIZE);
  });

  it('PT3-R3: a hero in a north door is lifted over the mask (its head overhangs a black cell); elsewhere not', () => {
    // 8x8: the corridor y 1 (x 1-6), the door (3, 2) in the room's top wall, the room [2, 3, 5, 5]
    const NW = 8;
    const open = new Set<string>(['3,2']);
    for (let x = 1; x <= 6; x++) open.add(`${x},1`);
    for (let x = 2; x <= 5; x++) for (let y = 3; y <= 5; y++) open.add(`${x},${y}`);
    const walk = (x: number, y: number) => open.has(`${x},${y}`);
    const cellRoom: RoomDef = { id: 'cell', rects: [[2, 3, 5, 5]],
      doors: [{ x: 3, y: 2, doorArt: { closed: 'door_plain', open: 'door_open' } }], roof: [2, 3, 5, 5] };
    const m = createMapData({ id: 'north-door', width: NW, height: NW, rooms: [cellRoom],
      collision: Array.from({ length: NW * NW }, (_, i) => (walk(i % NW, Math.floor(i / NW)) ? 4 : 1)),
      art: { tile: 48, chunk: 16, below: ['b.png'], above: [null], roofs: { cell: 'roof_cell.png' },
        doors: { door_plain: 'door_plain.png', door_open: 'door_open.png' } } });
    const fr = new FieldRooms();
    fr.setMap(m, new Container(), { roofs: { cell: Texture.WHITE }, doors: { door_plain: Texture.WHITE, door_open: Texture.EMPTY } },
      walk, { setHidden: vi.fn() });
    fr.update({ x: 3, y: 1 }, [], []);
    expect(fr.headZ([{ x: 3, y: 1 }])).toBeNull();                   // outside: no mask
    fr.update({ x: 3, y: 2 }, [{ x: 3, y: 2 }], []);
    expect(fr.masked(3, 1)).toBe(true);
    expect(fr.headZ([{ x: 3, y: 2 }])).toBe(fr.maskZIndex + 1);     // in the north door: over the black
    fr.update({ x: 3, y: 4 }, [], []);
    expect(fr.headZ([{ x: 3, y: 4 }])).toBeNull();                   // in the room: sorted by the feet again
  });

  // every room built so far, on its compiled map: from inside, no walkable cell outside the room shows, and the walkable
  // cells that show are exactly the room's rects and doors (no corridor or hall leaks in through the walls)
  const maps = readdirSync('assets/maps/ai').filter((f) => f.endsWith('.yaml') && f !== 'index.yaml')
    .map((f) => parse(readFileSync(`assets/maps/ai/${f}`, 'utf-8')) as MapData).filter((m) => (m.rooms ?? []).length);
  it('there are built rooms to check', () => expect(maps.length).toBeGreaterThan(0));
  for (const m of maps) {
    for (const r of m.rooms!) {
      it(`${m.id} ${r.id}: in each doorway the roof is hidden and no room or door cell is masked (D-PT3R-32)`, () => {
        const col = new CollisionMap(m);
        const fr = new FieldRooms();
        const tex = { roofs: Object.fromEntries(m.rooms!.map((x) => [x.id, Texture.WHITE])),
          doors: Object.fromEntries(Object.keys(m.art?.doors ?? {}).map((k) => [k, Texture.WHITE])) };
        fr.setMap(m, new Container(), tex, (x, y) => col.isWalkable(x, y), { setHidden: vi.fn() });
        for (const d of r.doors) {
          fr.update({ x: d.x, y: d.y }, [{ x: d.x, y: d.y }], []);
          expect(fr.inside, `door ${d.x},${d.y}`).toBe(r.id);
          expect(fr.roofVisible(r.id), `door ${d.x},${d.y}`).toBe(false);
          const lit: string[] = [];
          for (const [x0, y0, x1, y1] of r.rects) {
            for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (fr.masked(x, y)) lit.push(`${x},${y}`);
          }
          for (const o of r.doors) if (fr.masked(o.x, o.y)) lit.push(`door ${o.x},${o.y}`);
          expect(lit, `standing in ${d.x},${d.y}`).toEqual([]);
        }
      });

      it(`${m.id} ${r.id}: inside, only the room's own walkable cells show`, () => {
        const col = new CollisionMap(m);
        const walk = (x: number, y: number) => col.isWalkable(x, y);
        const live = withExits(m.rooms!, m.transitions ?? []).find((q) => q.id === r.id)!;   // CS-L350: its stairs too
        const shown = shownCells(live, m.width, m.height, walk);
        const leaks: string[] = [];
        for (const i of shown) {
          const x = i % m.width;
          const y = Math.floor(i / m.width);
          if (walk(x, y) && !inRoom(live, x, y)) leaks.push(`${x},${y}`);
        }
        expect(leaks).toEqual([]);
        for (const [x0, y0, x1, y1] of r.rects) {
          for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) expect(shown.has(y * m.width + x), `${x},${y}`).toBe(true);
        }
      });
    }
  }
});
