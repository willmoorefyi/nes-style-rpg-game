/**
 * CS-L350 (the classic playtest of 2026-12-12): "the stairway up has a large black bar covering the lower half of
 * the stairway sprite" (Cavern of Earth B2's annex, and more). A stair cut into a room's back wall has its walkable
 * foot row just outside the room's interior rects, so the room's inside view masked that row black. The fix
 * (roomState.withExits) makes every transition cell 4-adjacent to a room part of the room. This test scans every
 * compiled map: from inside each room, no cell of a stair (or any transition deco) opening off it is masked, and the
 * hero on the stair still sees the room.
 */
import { describe, it, expect, vi } from 'vitest';
import { Container, Texture } from 'pixi.js';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { parse } from 'yaml';
import { FieldRooms } from '../../src/scenes/exploration/FieldRooms.js';
import { withExits } from '../../src/scenes/exploration/roomState.js';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import type { MapData, RoomDef } from '../../src/types/index.js';

interface Deco { type: string; parts?: string[][]; x: number; y: number }

const inRects = (r: RoomDef, x: number, y: number) =>
  r.rects.some(([x0, y0, x1, y1]) => x >= x0 && x <= x1 && y >= y0 && y <= y1);
const N4 = [[1, 0], [-1, 0], [0, 1], [0, -1]];

const maps = readdirSync('assets/maps/ai').filter((f) => f.endsWith('.yaml') && f !== 'index.yaml')
  .map((f) => parse(readFileSync(`assets/maps/ai/${f}`, 'utf-8')) as MapData).filter((m) => (m.rooms ?? []).length);

/** The source's deco footprints (the compiled map keeps no objects). */
function decos(id: string): Deco[] {
  const p = `assets-src/maps/${id}.yaml`;
  if (!existsSync(p)) return [];
  const src = parse(readFileSync(p, 'utf-8').replace(/^#.*$/gm, '')) as { objects?: Deco[] };
  return (src.objects ?? []).filter((o) => o.type === 'deco' && Array.isArray(o.parts));
}

/** Per map, the stairs (transition cells) opening off a room's rects, with the room. */
const exits = maps.flatMap((m) => (m.transitions ?? []).flatMap((t) => {
  const room = m.rooms!.find((r) => !inRects(r, t.x, t.y) && !r.doors.some((d) => d.x === t.x && d.y === t.y)
    && N4.some(([dx, dy]) => inRects(r, t.x + dx, t.y + dy)));
  return room ? [{ m, room, x: t.x, y: t.y }] : [];
}));

describe('stairs off a room are drawn whole from inside it (CS-L350)', () => {
  it('the scan finds the six playtest stairs (the earth cavern annex among them)', () => {
    const ids = new Set(exits.map((e) => `${e.m.id}/${e.room.id}`));
    for (const k of ['cavern-earth-b2/annex', 'cornelia-castle-2f/guard_room', 'ice-cavern-b3/landing_room',
      'past-temple-2/cross_east', 'sea-shrine-b5/south_vestibule', 'sea-shrine-b5/west_vestibule']) {
      expect(ids.has(k), k).toBe(true);
    }
  });

  it('withExits adds each such stair cell to its room', () => {
    for (const e of exits) {
      const live = withExits(e.m.rooms!, e.m.transitions ?? []).find((r) => r.id === e.room.id)!;
      expect(inRects(live, e.x, e.y), `${e.m.id} ${e.x},${e.y}`).toBe(true);
    }
  });

  for (const e of exits) {
    it(`${e.m.id} ${e.room.id}: the stair at ${e.x},${e.y} is unmasked from the room and on its own cell`, () => {
      const col = new CollisionMap(e.m);
      const fr = new FieldRooms();
      const tex = { roofs: Object.fromEntries(e.m.rooms!.map((r) => [r.id, Texture.WHITE])),
        doors: Object.fromEntries(Object.keys(e.m.art?.doors ?? {}).map((k) => [k, Texture.WHITE])) };
      fr.setMap(e.m, new Container(), tex, (x, y) => col.isWalkable(x, y), { setHidden: vi.fn() });
      const deco = decos(e.m.id).find((o) => e.x >= o.x && e.x < o.x + o.parts![0].length
        && e.y >= o.y && e.y < o.y + o.parts!.length);
      const cells: [number, number][] = deco
        ? deco.parts!.flatMap((row, r) => row.map((_, c) => [deco.x + c, deco.y + r] as [number, number]))
        : [[e.x, e.y]];
      const [r0] = e.room.rects;
      for (const here of [{ x: r0[0], y: r0[1] }, { x: e.x, y: e.y }]) {
        fr.update(here, [here], []);
        expect(fr.inside, `at ${here.x},${here.y}`).toBe(e.room.id);
        const black = cells.filter(([x, y]) => fr.masked(x, y)).map(([x, y]) => `${x},${y}`);
        expect(black, `masked stair cells seen from ${here.x},${here.y}`).toEqual([]);
      }
    });
  }
});
