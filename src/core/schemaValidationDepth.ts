/**
 * Validator of a compiled map's `art.depth` (playtest fix 2, CS-L150; types/depth.ts). `validateBakedArt` calls it.
 * At least one rect, each [x0, y0, x1, y1] of integers on the map with x0 <= x1, y0 <= y1; at least one layer, each
 * `{image, factor}` with a non-empty image path and 0 < factor < 1, no other keys.
 */
import { ValidationError } from './schemaValidation.js';

function object(path: string, v: unknown): Record<string, unknown> {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new ValidationError(`${path}: expected object`);
  return v as Record<string, unknown>;
}

function onlyKeys(path: string, o: Record<string, unknown>, allowed: readonly string[]): void {
  const extra = Object.keys(o).filter((k) => !allowed.includes(k));
  if (extra.length) throw new ValidationError(`${path}: unknown key ${extra.join(', ')}`);
}

export function validateDepthArt(depth: unknown, width: number, height: number): void {
  const d = object('MapData.art.depth', depth);
  onlyKeys('MapData.art.depth', d, ['rects', 'layers']);
  if (!Array.isArray(d.rects) || d.rects.length === 0) {
    throw new ValidationError('MapData.art.depth.rects: expected a non-empty array');
  }
  d.rects.forEach((r: unknown, i) => {
    const ok = Array.isArray(r) && r.length === 4 && r.every((v) => Number.isInteger(v))
      && r[0] >= 0 && r[1] >= 0 && r[0] <= r[2] && r[1] <= r[3] && r[2] < width && r[3] < height;
    if (!ok) throw new ValidationError(`MapData.art.depth.rects[${i}]: expected [x0, y0, x1, y1] on the ${width}x${height} map`);
  });
  if (!Array.isArray(d.layers) || d.layers.length === 0) {
    throw new ValidationError('MapData.art.depth.layers: expected a non-empty array');
  }
  d.layers.forEach((l: unknown, i) => {
    const path = `MapData.art.depth.layers[${i}]`;
    const o = object(path, l);
    onlyKeys(path, o, ['image', 'factor']);
    if (typeof o.image !== 'string' || o.image === '') throw new ValidationError(`${path}.image: expected a path`);
    if (typeof o.factor !== 'number' || !(o.factor > 0 && o.factor < 1)) {
      throw new ValidationError(`${path}.factor: expected a number in (0, 1)`);
    }
  });
}
