/**
 * PT3 (docs/PLAYTEST_PT3_PLAN.md 1, R1): rooms with doors, as in the NES original. A room is a set of interior cells (inclusive
 * rects) behind one or more door cells. From outside, its roof (the map's wall-top art, baked by the compiler) covers
 * it; inside, everything outside the room is black. A locked door is an ordinary `keyItemGates` entry on the door cell
 * (`requiredItem: mystic_key`); the room itself carries no lock.
 */

/** One door of a room: a walkable cell on the border of one of its rects, or the cell just outside it. */
export interface RoomDoor {
  x: number;
  y: number;
  /** The door's art (kit part names, baked into `art.doors`): `closed` normally, `open` while someone stands in it. */
  doorArt?: { closed: string; open: string };
}

/** A room of a map (`MapData.rooms`; the door cells count as inside). */
export interface RoomDef {
  id: string;
  /** Inclusive interior rects `[x0, y0, x1, y1]`. */
  rects: [number, number, number, number][];
  doors: RoomDoor[];
  /** Compiled: the bounding box `[x0, y0, x1, y1]` of the roof overlay `art.roofs[id]` (opaque on the roof cells). */
  roof?: [number, number, number, number];
}

/** `MapData` fields of the rooms. */
export interface MapDataRoomFields {
  rooms?: RoomDef[];
}

/** `BakedMapArt` fields of the rooms: the roof overlay per room id and the door art per kit part name. */
export interface BakedRoomArt {
  roofs?: Record<string, string>;
  doors?: Record<string, string>;
}
