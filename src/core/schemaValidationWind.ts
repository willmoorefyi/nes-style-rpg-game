/**
 * CS-5 (docs/CLASSIC_SITES_PLAN.md 3.1 M5, M9): the validators of the ORDEAL wave's site fields (types/sites.ts):
 * the Stormspire's gusts and the Eyrie's cracking floors. `schemaValidationSites.validateMapSiteFields` calls
 * `validateWindFields`.
 */
import { ValidationError } from './schemaValidation.js';
import { MAX_CRACK_CELLS, MAX_GUST_CELLS } from '../systems/fieldRulesWind.js';

type Rec = Record<string, unknown>;

const isInt = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v);
const DIRS = new Set(['up', 'down', 'left', 'right']);

function object(path: string, v: unknown): Rec {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new ValidationError(`${path}: expected object`);
  return v as Rec;
}

function list(path: string, v: unknown): unknown[] {
  if (!Array.isArray(v) || v.length === 0) throw new ValidationError(`${path}: expected a non-empty array`);
  return v;
}

function strings(path: string, v: unknown): void {
  if (!list(path, v).every((s) => typeof s === 'string')) throw new ValidationError(`${path}: expected strings`);
}

function onMap(path: string, c: unknown, width: number, height: number): [number, number] {
  if (!Array.isArray(c) || c.length !== 2 || !c.every(isInt) || c[0] < 0 || c[1] < 0 || c[0] >= width || c[1] >= height) {
    throw new ValidationError(`${path}: expected [x, y] on the ${width}x${height} map`);
  }
  return [c[0], c[1]];
}

/** M5: unique ids, rects on the map, a direction, 1-2 cells (CS-L180: a drift), optional flags. */
function gusts(v: unknown, width: number, height: number): void {
  const ids = new Set<string>();
  list('MapData.gusts', v).forEach((g, i) => {
    const path = `MapData.gusts[${i}]`;
    const o = object(path, g);
    if (typeof o.id !== 'string' || ids.has(o.id)) throw new ValidationError(`${path}.id: expected a unique string`);
    ids.add(o.id);
    list(`${path}.rects`, o.rects).forEach((r, j) => {
      if (!Array.isArray(r) || r.length !== 4 || !r.every(isInt) || r[0] < 0 || r[1] < 0 || r[0] > r[2] || r[1] > r[3]
        || r[2] >= width || r[3] >= height) {
        throw new ValidationError(`${path}.rects[${j}]: expected [x0, y0, x1, y1] on the ${width}x${height} map`);
      }
    });
    if (typeof o.dir !== 'string' || !DIRS.has(o.dir)) throw new ValidationError(`${path}.dir: expected up, down, left or right`);
    if (!isInt(o.cells) || o.cells < 1 || o.cells > MAX_GUST_CELLS) {
      throw new ValidationError(`${path}.cells: expected an integer in [1, ${MAX_GUST_CELLS}] (a drift, CS-L180)`);
    }
    for (const k of ['requiredFlag', 'calmFlag']) {
      if (o[k] !== undefined && typeof o[k] !== 'string') throw new ValidationError(`${path}.${k}: expected string`);
    }
  });
}

/** M9: unique ids, cells on the map (at most MAX_CRACK_CELLS on a map, no cell twice), a drop, one flag per cell. */
function cracks(v: unknown, width: number, height: number): void {
  const ids = new Set<string>();
  const seen = new Set<string>();
  list('MapData.cracks', v).forEach((k, i) => {
    const path = `MapData.cracks[${i}]`;
    const o = object(path, k);
    if (typeof o.id !== 'string' || ids.has(o.id)) throw new ValidationError(`${path}.id: expected a unique string`);
    ids.add(o.id);
    const cells = list(`${path}.cells`, o.cells).map((c, j) => onMap(`${path}.cells[${j}]`, c, width, height));
    for (const [x, y] of cells) {
      if (seen.has(`${x},${y}`)) throw new ValidationError(`${path}.cells: (${x},${y}) is in two cracks`);
      seen.add(`${x},${y}`);
    }
    const d = object(`${path}.drop`, o.drop);
    if (typeof d.map !== 'string' || typeof d.entrance !== 'string') throw new ValidationError(`${path}.drop: expected {map, entrance}`);
    if (o.flags !== undefined) {
      strings(`${path}.flags`, o.flags);
      if ((o.flags as string[]).length !== cells.length) throw new ValidationError(`${path}.flags: expected one flag per cell (${cells.length})`);
    }
    if (o.text !== undefined) strings(`${path}.text`, o.text);
    if (o.once !== undefined && typeof o.once !== 'boolean') throw new ValidationError(`${path}.once: expected a boolean`);
    if (o.brokenFlag !== undefined && (typeof o.brokenFlag !== 'string' || o.once !== true)) {
      throw new ValidationError(`${path}.brokenFlag: expected a string on a \`once\` crack (CS-L181)`);
    }
    if (o.once === true && o.flags !== undefined) throw new ValidationError(`${path}.flags: a \`once\` crack has no marks (CS-L181)`);
  });
  if (seen.size > MAX_CRACK_CELLS) throw new ValidationError(`MapData.cracks: ${seen.size} crack cells, at most ${MAX_CRACK_CELLS} on a map`);
}

/** CS-5's map fields (shapes only). */
export function validateWindFields(data: Rec, width: number, height: number): void {
  if (data.gusts !== undefined) gusts(data.gusts, width, height);
  if (data.cracks !== undefined) cracks(data.cracks, width, height);
}
