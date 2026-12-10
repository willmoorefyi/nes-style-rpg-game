/**
 * CS-6 (docs/CLASSIC_SITES_PLAN.md 3.1 M11): the validators of a site map's step-count fields (types/sitesTide.ts):
 * the tide (`tide`) and the flame timers (`timers`). `schemaValidationSites.validateMapSiteFields` calls
 * `validateTideFields`. A derived flag is a site flag that no lever or chest sets (D-CS22); a timer's start flag is
 * set only by a lever that may be pulled again (never `once`), so a flame gone out can always be relit.
 */
import { ValidationError } from './schemaValidation.js';
import { SITE_FLAG } from './GameFlags.js';

type Rec = Record<string, unknown>;

const isInt = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v);

function object(path: string, v: unknown): Rec {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new ValidationError(`${path}: expected object`);
  return v as Rec;
}

function siteFlag(path: string, v: unknown): string {
  if (typeof v !== 'string' || !SITE_FLAG.test(v)) throw new ValidationError(`${path}: expected a site flag CS<nn>_<NAME>`);
  return v;
}

/** The tide and timers of one map's raw data, and the levers and chests that may not set their flags. */
export function validateTideFields(data: Rec): void {
  const derived = new Set<string>();
  const starts = new Set<string>();
  if (data.tide !== undefined) {
    const t = object('MapData.tide', data.tide);
    if (!isInt(t.period) || t.period < 2 || t.period > 64) throw new ValidationError('MapData.tide.period: expected an integer 2-64');
    derived.add(siteFlag('MapData.tide.highFlag', t.highFlag));
  }
  if (data.timers !== undefined) {
    if (!Array.isArray(data.timers) || data.timers.length === 0) throw new ValidationError('MapData.timers: expected a non-empty array');
    const ids = new Set<string>();
    data.timers.forEach((v: unknown, i) => {
      const path = `MapData.timers[${i}]`;
      const o = object(path, v);
      if (typeof o.id !== 'string' || ids.has(o.id)) throw new ValidationError(`${path}.id: expected a unique string`);
      ids.add(o.id);
      if (!isInt(o.steps) || o.steps < 4 || o.steps > 400) throw new ValidationError(`${path}.steps: expected an integer 4-400`);
      const lit = siteFlag(`${path}.litFlag`, o.litFlag);
      const start = siteFlag(`${path}.startFlag`, o.startFlag);
      if (lit === start || derived.has(lit) || starts.has(start)) throw new ValidationError(`${path}: its flags must be its own`);
      derived.add(lit);
      starts.add(start);
    });
  }
  if (!derived.size) return;
  const clash = (f: string): boolean => derived.has(f) || starts.has(f);
  if ([...starts].some((f) => derived.has(f))) throw new ValidationError('MapData.timers: a start flag is also a derived flag');
  (Array.isArray(data.inspect) ? data.inspect as unknown[] : []).forEach((c, i) => {
    const o = object(`MapData.inspect[${i}]`, c);
    if (typeof o.setFlag === 'string' && derived.has(o.setFlag)) throw new ValidationError(`MapData.inspect[${i}].setFlag: ${o.setFlag} is derived`);
    if (typeof o.clearFlag === 'string' && clash(o.clearFlag)) throw new ValidationError(`MapData.inspect[${i}].clearFlag: ${o.clearFlag} is derived`);
    if (typeof o.toggleFlag === 'string' && clash(o.toggleFlag)) throw new ValidationError(`MapData.inspect[${i}].toggleFlag: ${o.toggleFlag} is derived`);
    if (typeof o.setFlag === 'string' && starts.has(o.setFlag) && o.once) {
      throw new ValidationError(`MapData.inspect[${i}]: the lever of a timer's start flag may not be once (the flame is relit there)`);
    }
  });
  (Array.isArray(data.npcs) ? data.npcs as unknown[] : []).forEach((n, i) => {
    const o = object(`MapData.npcs[${i}]`, n);
    if (typeof o.chestFlag === 'string' && clash(o.chestFlag)) throw new ValidationError(`MapData.npcs[${i}].chestFlag: ${o.chestFlag} is derived`);
  });
  (Array.isArray(data.sequences) ? data.sequences as unknown[] : []).forEach((s, i) => {
    const o = object(`MapData.sequences[${i}]`, s);
    if (typeof o.flag === 'string' && clash(o.flag)) throw new ValidationError(`MapData.sequences[${i}].flag: ${o.flag} is derived`);
  });
}
