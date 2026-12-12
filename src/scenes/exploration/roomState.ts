/**
 * The pure state of the rooms (PT3-R1, docs/PLAYTEST_PT3_PLAN.md R1; types/rooms.ts): which room a cell is in (its
 * rects or its doors: the door cell counts as inside), what the inside view shows, and per frame which roofs show and
 * which doors stand open. No PixiJS; FieldRooms.ts draws it.
 */
import type { RoomDef } from '../../types/index.js';

export type Cell = { x: number; y: number };

/** The wall rows above a room's top row that its inside view shows (the wall face, two rows, and its top). */
export const BACK_WALL_ROWS = 3;

export function inRects(room: RoomDef, c: Cell): boolean {
  return room.rects.some(([x0, y0, x1, y1]) => c.x >= x0 && c.x <= x1 && c.y >= y0 && c.y <= y1);
}

export function isDoor(room: RoomDef, c: Cell): boolean {
  return room.doors.some((d) => d.x === c.x && d.y === c.y);
}

/** The room the cell is in (on its rects or doors), or null outside every room. */
export function roomAt(rooms: readonly RoomDef[] | undefined, c: Cell): RoomDef | null {
  return rooms?.find((r) => inRects(r, c) || isDoor(r, c)) ?? null;
}

/** Both cells in the same room, or both outside every room: what one sees from the other. */
export function sameRegion(rooms: readonly RoomDef[] | undefined, a: Cell, b: Cell): boolean {
  return roomAt(rooms, a)?.id === roomAt(rooms, b)?.id;
}

/**
 * The rooms with their exits (CS-L350, the classic playtest of 2026-12-12): a transition cell 4-adjacent to a room's
 * rects (a stair cut into its back wall, its walkable foot row just outside the interior box) belongs to that room,
 * so the inside view shows it and the wall art above it, and the hero on it still sees the room. Before, the mask
 * blacked out the stair's foot row (a black bar over the stairway's lower half on six maps). Each exit run is added
 * as a one-row or one-column rect; a cell already in a room's rects or doors is left alone.
 */
export function withExits(rooms: readonly RoomDef[], transitions: readonly Cell[]): RoomDef[] {
  const taken = (c: Cell) => rooms.some((r) => inRects(r, c) || isDoor(r, c));
  const free = transitions.filter((t) => !taken(t));
  const claimed = new Set<string>();
  return rooms.map((room) => {
    const cells: Cell[] = [];
    const near = (c: Cell) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
      const n = { x: c.x + dx, y: c.y + dy };
      return inRects(room, n) || cells.some((e) => e.x === n.x && e.y === n.y);
    });
    for (let grew = true; grew;) {
      grew = false;
      for (const t of free) {
        if (claimed.has(`${t.x},${t.y}`) || !near(t)) continue;
        claimed.add(`${t.x},${t.y}`);
        cells.push({ x: t.x, y: t.y });
        grew = true;
      }
    }
    if (!cells.length) return room;
    const extra = cells.map((c) => [c.x, c.y, c.x, c.y] as [number, number, number, number]);
    return { ...room, rects: [...room.rects, ...extra] };
  });
}

/**
 * The cells the inside view of `room` shows (indices y * width + x): its rects and doors, its back wall (the
 * unwalkable cells up to BACK_WALL_ROWS above each rect's top, in the rect's columns), and every unwalkable cell
 * 8-adjacent to those (its side and front walls). Every walkable cell outside the room stays dark.
 */
export function shownCells(room: RoomDef, width: number, height: number,
  walkable: (x: number, y: number) => boolean): Set<number> {
  const shown = new Set<number>();
  const on = (x: number, y: number) => x >= 0 && y >= 0 && x < width && y < height;
  const add = (x: number, y: number) => { if (on(x, y)) shown.add(y * width + x); };
  for (const [x0, y0, x1, y1] of room.rects) {
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) add(x, y);
    for (let x = x0; x <= x1; x++) {
      for (let y = y0 - 1; y >= y0 - BACK_WALL_ROWS && on(x, y) && !walkable(x, y); y--) add(x, y);
    }
  }
  for (const d of room.doors) add(d.x, d.y);
  for (const i of [...shown]) {
    const x = i % width;
    const y = Math.floor(i / width);
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) if (on(x + dx, y + dy) && !walkable(x + dx, y + dy)) add(x + dx, y + dy);
    }
  }
  return shown;
}

export interface RoomView {
  /** The id of the room the hero is in, or null outside. */
  inside: string | null;
  /** Per room id: whether its roof shows (every room but the one the hero is in). */
  roofs: Record<string, boolean>;
  /** The door cells ("x,y") someone stands in: they show their open art. */
  openDoors: string[];
}

/** The view for the hero on `here`, with `occupied` the cells the hero and the NPCs stand on (or step onto). */
export function roomView(rooms: readonly RoomDef[] | undefined, here: Cell, occupied: readonly Cell[]): RoomView {
  const inside = roomAt(rooms, here)?.id ?? null;
  const roofs: Record<string, boolean> = {};
  const openDoors: string[] = [];
  for (const r of rooms ?? []) {
    roofs[r.id] = r.id !== inside;
    for (const d of r.doors) if (occupied.some((c) => c.x === d.x && c.y === d.y)) openDoors.push(`${d.x},${d.y}`);
  }
  return { inside, roofs, openDoors };
}
