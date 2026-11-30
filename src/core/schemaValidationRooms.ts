/**
 * Validator of a map's `rooms` list (PT3-R1, docs/PLAYTEST_PT3_PLAN.md R1; types/rooms.ts). `validateMapData` calls
 * it. Rects on the map; each door on a rect's border or the cell just outside it (4-adjacent), and walkable on foot;
 * rooms disjoint (rects and doors); the compiled `roof` box on the map; `doorArt` names both frames.
 */
import { ValidationError } from './schemaValidation.js';
import { terrainAllows } from '../systems/fieldRules.js';
import { TerrainType } from '../types/index.js';

const ROOM_KEYS = new Set(['id', 'rects', 'doors', 'roof']);
const DOOR_KEYS = new Set(['x', 'y', 'doorArt']);

function object(path: string, v: unknown): Record<string, unknown> {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new ValidationError(`${path}: expected object`);
  return v as Record<string, unknown>;
}

function keys(path: string, o: Record<string, unknown>, allowed: Set<string>): void {
  const extra = Object.keys(o).filter((k) => !allowed.has(k));
  if (extra.length) throw new ValidationError(`${path}: unknown key ${extra.join(', ')}`);
}

function isInt(v: unknown): v is number {
  return typeof v === 'number' && Number.isInteger(v);
}

/** An inclusive box [x0, y0, x1, y1] on a width x height map. */
function box(path: string, v: unknown, width: number, height: number): [number, number, number, number] {
  if (!Array.isArray(v) || v.length !== 4 || !v.every(isInt)) throw new ValidationError(`${path}: expected [x0, y0, x1, y1]`);
  const [x0, y0, x1, y1] = v as number[];
  if (x0 > x1 || y0 > y1) throw new ValidationError(`${path}: expected x0 <= x1 and y0 <= y1, got ${JSON.stringify(v)}`);
  if (x0 < 0 || y0 < 0 || x1 >= width || y1 >= height) {
    throw new ValidationError(`${path}: ${JSON.stringify(v)} off the ${width}x${height} map`);
  }
  return [x0, y0, x1, y1];
}

const inBox = ([x0, y0, x1, y1]: number[], x: number, y: number) => x >= x0 && x <= x1 && y >= y0 && y <= y1;

/** On the rect's border (inside it, on its edge) or the cell just outside an edge (not a corner diagonal). */
function besideRect(r: number[], x: number, y: number): boolean {
  const [x0, y0, x1, y1] = r;
  if (inBox(r, x, y)) return x === x0 || x === x1 || y === y0 || y === y1;
  const alongX = x >= x0 && x <= x1 && (y === y0 - 1 || y === y1 + 1);
  const alongY = y >= y0 && y <= y1 && (x === x0 - 1 || x === x1 + 1);
  return alongX || alongY;
}

/** Walkable on foot as the field reads the compiled collision (CollisionMap / fieldRules.baseTerrain). */
function walkable(collision: readonly number[], width: number, x: number, y: number): boolean {
  const v = collision[y * width + x];
  const t = (v >= 0 && v <= 9) || (v >= TerrainType.Lake && v <= TerrainType.Snow) ? v : TerrainType.Wall;
  return terrainAllows('walking', t);
}

export function validateRooms(value: unknown, width: number, height: number, collision: readonly number[]): void {
  if (!Array.isArray(value)) throw new ValidationError('MapData.rooms: expected array');
  const owner = new Map<number, string>();
  const ids = new Set<string>();
  value.forEach((e: unknown, i) => {
    const path = `MapData.rooms[${i}]`;
    const o = object(path, e);
    keys(path, o, ROOM_KEYS);
    if (typeof o.id !== 'string' || !/^[a-z0-9_]+$/.test(o.id)) throw new ValidationError(`${path}.id: expected a snake_case id`);
    if (ids.has(o.id)) throw new ValidationError(`${path}.id: duplicate room id ${o.id}`);
    ids.add(o.id);
    if (!Array.isArray(o.rects) || !o.rects.length) throw new ValidationError(`${path}.rects: expected a non-empty array`);
    const rects = o.rects.map((r: unknown, k: number) => box(`${path}.rects[${k}]`, r, width, height));
    if (!Array.isArray(o.doors) || !o.doors.length) throw new ValidationError(`${path}.doors: expected a non-empty array`);
    const cells: number[] = [];
    for (const r of rects) for (let y = r[1]; y <= r[3]; y++) for (let x = r[0]; x <= r[2]; x++) cells.push(y * width + x);
    o.doors.forEach((d: unknown, k: number) => {
      const dp = `${path}.doors[${k}]`;
      const door = object(dp, d);
      keys(dp, door, DOOR_KEYS);
      if (!isInt(door.x) || !isInt(door.y) || door.x < 0 || door.y < 0 || door.x >= width || door.y >= height) {
        throw new ValidationError(`${dp}: expected a cell on the ${width}x${height} map`);
      }
      const { x, y } = door;
      if (!rects.some((r) => besideRect(r, x, y)) || rects.some((r) => inBox(r, x, y) && !besideRect(r, x, y))) {
        throw new ValidationError(`${dp}: (${x}, ${y}) is not on a rect's border or just outside it`);
      }
      if (!walkable(collision, width, x, y)) throw new ValidationError(`${dp}: (${x}, ${y}) is not walkable`);
      if (door.doorArt !== undefined) {
        const a = object(`${dp}.doorArt`, door.doorArt);
        if (typeof a.closed !== 'string' || typeof a.open !== 'string' || Object.keys(a).length !== 2) {
          throw new ValidationError(`${dp}.doorArt: expected {closed, open} kit part names`);
        }
      }
      cells.push(y * width + x);
    });
    for (const c of new Set(cells)) {
      const other = owner.get(c);
      if (other !== undefined) {
        throw new ValidationError(`${path}: rooms ${other} and ${o.id} overlap at (${c % width}, ${Math.floor(c / width)})`);
      }
      owner.set(c, o.id);
    }
    if (o.roof !== undefined) box(`${path}.roof`, o.roof, width, height);
  });
}
