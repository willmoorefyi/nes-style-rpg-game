/**
 * CS-3 (docs/CLASSIC_SITES_PLAN.md 3.1 M5, M6; the wave's engine work CS-3-M): the validators of the site fields the
 * EARTH sites add (types/sites.ts): the rail lines (`conveyors`), the wardens' blinks (`blinks`), the rot mist's
 * drift (`mist`) and the water patches of the compiled `water`. `schemaValidationSites.validateMapSiteFields` calls
 * `validateRailFields`.
 */
import { ValidationError } from './schemaValidation.js';

type Rec = Record<string, unknown>;

const isInt = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v);

function object(path: string, v: unknown): Rec {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new ValidationError(`${path}: expected object`);
  return v as Rec;
}

function list(path: string, v: unknown): unknown[] {
  if (!Array.isArray(v) || v.length === 0) throw new ValidationError(`${path}: expected a non-empty array`);
  return v;
}

/** A 15-bit colour 0xRRGGBB (each channel's low 3 bits repeat its top 3, as the 5-bit palette's). */
export function is15(v: unknown): boolean {
  return isInt(v) && v >= 0 && v <= 0xffffff && ((v >> 16) & 7) === ((v >> 21) & 7) && ((v >> 8) & 7) === ((v >> 13) & 7)
    && (v & 7) === ((v >> 5) & 7);
}

/** Runs [y, x0, x1] on the map. */
export function rows(path: string, v: unknown, width: number, height: number): void {
  list(path, v).forEach((r, i) => {
    if (!Array.isArray(r) || r.length !== 3 || !r.every(isInt) || r[0] < 0 || r[0] >= height || r[1] < 0 || r[1] > r[2] || r[2] >= width) {
      throw new ValidationError(`${path}[${i}]: expected [y, x0, x1] on the ${width}x${height} map`);
    }
  });
}

/** M5: each line an id, a path of 4-neighbour steps on the map (two cells at least), an optional flag; a line's end
 *  is no line's start (a ride never chains into another), and on a shared start a line without a flag comes last
 *  (else the lines after it could never be taken). */
function conveyors(v: unknown, width: number, height: number): void {
  const ids = new Set<string>();
  const lines = list('MapData.conveyors', v).map((c, i) => {
    const path = `MapData.conveyors[${i}]`;
    const o = object(path, c);
    if (typeof o.id !== 'string' || ids.has(o.id)) throw new ValidationError(`${path}.id: expected a unique string`);
    ids.add(o.id);
    const cells = list(`${path}.path`, o.path) as unknown[];
    if (cells.length < 2) throw new ValidationError(`${path}.path: expected two cells at least`);
    cells.forEach((p, j) => {
      if (!Array.isArray(p) || p.length !== 2 || !p.every(isInt)) throw new ValidationError(`${path}.path[${j}]: expected [x, y]`);
      if (p[0] < 0 || p[1] < 0 || p[0] >= width || p[1] >= height) throw new ValidationError(`${path}.path[${j}]: off the map`);
      const q = cells[j - 1] as number[] | undefined;
      if (q && Math.abs(q[0] - p[0]) + Math.abs(q[1] - p[1]) !== 1) throw new ValidationError(`${path}.path[${j}]: not a 4-neighbour of the cell before`);
    });
    if (o.requiredFlag !== undefined && typeof o.requiredFlag !== 'string') throw new ValidationError(`${path}.requiredFlag: expected string`);
    if (o.ride !== undefined && o.ride !== 'cart' && o.ride !== 'slide') throw new ValidationError(`${path}.ride: expected cart or slide`);
    for (const k of ['back', 'keepFacing']) if (o[k] !== undefined && typeof o[k] !== 'boolean') throw new ValidationError(`${path}.${k}: expected boolean`);
    if (o.text !== undefined && (!Array.isArray(o.text) || !o.text.every((s) => typeof s === 'string'))) {
      throw new ValidationError(`${path}.text: expected string[]`);
    }
    return { id: o.id, path: cells as number[][], flag: o.requiredFlag as string | undefined };
  });
  const key = (p: number[]): string => `${p[0]},${p[1]}`;
  const starts = new Set(lines.map((l) => key(l.path[0])));
  for (const l of lines) {
    if (starts.has(key(l.path[l.path.length - 1]))) throw new ValidationError(`MapData.conveyors ${l.id}: its end is a line's start`);
    const before = lines.slice(0, lines.indexOf(l)).find((b) => key(b.path[0]) === key(l.path[0]) && !b.flag);
    if (before) throw new ValidationError(`MapData.conveyors ${l.id}: never taken (${before.id} starts on its cell with no flag and comes first)`);
  }
}

function blinks(v: unknown): void {
  list('MapData.blinks', v).forEach((b, i) => {
    const path = `MapData.blinks[${i}]`;
    const o = object(path, b);
    for (const k of ['flag', 'eyesFlag']) if (typeof o[k] !== 'string') throw new ValidationError(`${path}.${k}: expected string`);
    for (const k of ['openMs', 'shutMs']) if (!isInt(o[k]) || (o[k] as number) <= 0) throw new ValidationError(`${path}.${k}: expected a positive integer`);
    if (!isInt(o.warnMs) || o.warnMs < 0 || o.warnMs > (o.shutMs as number)) throw new ValidationError(`${path}.warnMs: expected 0 to shutMs`);
    if (!isInt(o.phaseMs) || o.phaseMs < 0) throw new ValidationError(`${path}.phaseMs: expected a whole number >= 0`);
    if (o.text !== undefined && (!Array.isArray(o.text) || !o.text.every((s) => typeof s === 'string'))) {
      throw new ValidationError(`${path}.text: expected string[]`);
    }
  });
}

/** CS-L172: each refusal its rects on the map, a non-empty text and an optional `unlessFlag`. */
function refusals(v: unknown, width: number, height: number): void {
  list('MapData.refusals', v).forEach((r, i) => {
    const path = `MapData.refusals[${i}]`;
    const o = object(path, r);
    list(`${path}.rects`, o.rects).forEach((q, j) => {
      if (!Array.isArray(q) || q.length !== 4 || !q.every(isInt) || q[0] < 0 || q[1] < 0 || q[0] > q[2] || q[1] > q[3]
        || q[2] >= width || q[3] >= height) throw new ValidationError(`${path}.rects[${j}]: expected [x0, y0, x1, y1] on the map`);
    });
    if (!list(`${path}.text`, o.text).every((t) => typeof t === 'string' && t !== '')) {
      throw new ValidationError(`${path}.text: expected non-empty strings`);
    }
    if (o.unlessFlag !== undefined && typeof o.unlessFlag !== 'string') throw new ValidationError(`${path}.unlessFlag: expected string`);
  });
}

function mist(v: unknown, width: number, height: number): void {
  list('MapData.mist', v).forEach((m, i) => {
    const path = `MapData.mist[${i}]`;
    const o = object(path, m);
    if (typeof o.flag !== 'string') throw new ValidationError(`${path}.flag: expected string`);
    rows(`${path}.rows`, o.rows, width, height);
    if (!Array.isArray(o.colors) || o.colors.length !== 2 || !o.colors.every(is15)) {
      throw new ValidationError(`${path}.colors: expected two 15-bit colours`);
    }
  });
}

/** The compiled water's patches: a flag, its runs, wet or dry. */
export function waterPatches(v: unknown, width: number, height: number): void {
  list('MapData.water.patches', v).forEach((p, i) => {
    const path = `MapData.water.patches[${i}]`;
    const o = object(path, p);
    if (typeof o.flag !== 'string') throw new ValidationError(`${path}.flag: expected string`);
    if (typeof o.wet !== 'boolean') throw new ValidationError(`${path}.wet: expected boolean`);
    rows(`${path}.rows`, o.rows, width, height);
  });
}

/** CS-4 (M5 ice): rects [x0, y0, x1, y1] on the map, x0 <= x1, y0 <= y1. */
function slick(v: unknown, width: number, height: number): void {
  list('MapData.slick', v).forEach((r, i) => {
    if (!Array.isArray(r) || r.length !== 4 || !r.every(isInt) || r[0] < 0 || r[1] < 0 || r[0] > r[2] || r[1] > r[3]
      || r[2] >= width || r[3] >= height) {
      throw new ValidationError(`MapData.slick[${i}]: expected [x0, y0, x1, y1] on the ${width}x${height} map`);
    }
  });
}

/** CS-3's map fields (shapes only), and CS-4's glare ice. */
export function validateRailFields(data: Rec, width: number, height: number): void {
  if (data.conveyors !== undefined) conveyors(data.conveyors, width, height);
  if (data.blinks !== undefined) blinks(data.blinks);
  if (data.mist !== undefined) mist(data.mist, width, height);
  if (data.refusals !== undefined) refusals(data.refusals, width, height);   // CS-L172
  if (data.slick !== undefined) slick(data.slick, width, height);
  if (data.noCanoe !== undefined && data.noCanoe !== true) throw new ValidationError('MapData.noCanoe: expected true');
  if (data.canoe !== undefined && data.canoe !== true) throw new ValidationError('MapData.canoe: expected true');   // CS-L330
}
