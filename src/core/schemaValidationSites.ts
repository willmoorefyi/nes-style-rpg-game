/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 3.2 G1, G3): the validators of the site fields (types/sites.ts) on a map, and
 * of `assets/data/sites.yaml` (`validateSitesData`). `validateMapData` calls `validateMapSiteFields`; which maps may
 * carry the fields at all (D-CS18) is a repository rule, checked by `siteFieldErrors` against sites.yaml
 * (`tests/data/sites.test.ts`).
 */
import { ValidationError } from './schemaValidation.js';
import { validateRailFields, waterPatches } from './schemaValidationRails.js';
import { validateWindFields } from './schemaValidationWind.js';
import { validateTideFields } from './schemaValidationTide.js';
import { SITE_FLAG } from './GameFlags.js';
import { SITE_INSPECT_FIELDS, SITE_MAP_FIELDS, SITE_NPC_FIELDS } from '../types/sites.js';
import type { SiteBand, SiteData, SiteDoor, SiteMap, SitesData } from '../types/sites.js';

type Rec = Record<string, unknown>;

function object(path: string, v: unknown): Rec {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new ValidationError(`${path}: expected object`);
  return v as Rec;
}

function strings(path: string, v: unknown): string[] {
  if (!Array.isArray(v) || !v.every((s) => typeof s === 'string')) throw new ValidationError(`${path}: expected string[]`);
  return v as string[];
}

const isInt = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v);

function cell(path: string, v: unknown, width: number, height: number): void {
  if (!Array.isArray(v) || v.length !== 2 || !v.every(isInt)) throw new ValidationError(`${path}: expected [x, y]`);
  const [x, y] = v as number[];
  if (x < 0 || y < 0 || x >= width || y >= height) throw new ValidationError(`${path}: (${x}, ${y}) off the map`);
}

/** M2's inspect fields: at most one flag effect, flags named as strings, line lists of strings. */
function inspectFields(path: string, c: Rec): void {
  const effects = ['setFlag', 'clearFlag', 'toggleFlag'].filter((k) => c[k] !== undefined);
  if (effects.length > 1) throw new ValidationError(`${path}: at most one of setFlag, clearFlag, toggleFlag (${effects.join(', ')})`);
  for (const k of ['setFlag', 'clearFlag', 'toggleFlag', 'requiredFlag']) {
    if (c[k] !== undefined && typeof c[k] !== 'string') throw new ValidationError(`${path}.${k}: expected string`);
  }
  for (const k of ['blockedText', 'onText', 'offText', 'requiredFlags']) if (c[k] !== undefined) strings(`${path}.${k}`, c[k]);
  if (c.once !== undefined && typeof c.once !== 'boolean') throw new ValidationError(`${path}.once: expected boolean`);
  if (c.shake !== undefined && !(isInt(c.shake) && c.shake > 0 && c.shake <= 2000)) throw new ValidationError(`${path}.shake: expected ms in 1..2000`);
  const leverOnly = ['once', 'requiredFlag', 'requiredFlags', 'blockedText', 'onText', 'offText', 'shake'].filter((k) => c[k] !== undefined);
  if (leverOnly.length && effects.length === 0) throw new ValidationError(`${path}: ${leverOnly.join(', ')} only on a lever (setFlag, clearFlag or toggleFlag)`);
}

/** CS-7 (M10): a herd NPC's placements: at least two cells on the map, the first its own cell; it never wanders and
 *  is no chest (a chest must stay where its flag says). */
function placementsField(path: string, o: Rec, width: number, height: number): void {
  if (!Array.isArray(o.placements) || o.placements.length < 2) throw new ValidationError(`${path}.placements: expected [[x, y], ...] (2 or more)`);
  o.placements.forEach((c: unknown, j) => cell(`${path}.placements[${j}]`, c, width, height));
  const [x, y] = o.placements[0] as number[];
  if (x !== o.x || y !== o.y) throw new ValidationError(`${path}.placements[0]: expected the NPC's own cell (${String(o.x)}, ${String(o.y)})`);
  if (o.wander || o.chestFlag !== undefined) throw new ValidationError(`${path}.placements: not on a wandering NPC or a chest`);
}

/** M7: the dark's areas (on the map), its light flag and its two radii (whole cells, the lit one at least the unlit). */
function darkField(o: Rec, width: number, height: number): void {
  if (typeof o.lightFlag !== 'string') throw new ValidationError('MapData.dark.lightFlag: expected string');
  for (const k of ['radius', 'radiusUnlit']) {
    if (!isInt(o[k]) || (o[k] as number) < 0) throw new ValidationError(`MapData.dark.${k}: expected a whole number >= 0`);
  }
  if ((o.radius as number) < (o.radiusUnlit as number)) throw new ValidationError('MapData.dark: radius below radiusUnlit');
  if (o.all !== undefined && o.all !== true) throw new ValidationError('MapData.dark.all: expected true');
  if ((o.all === true) === (o.rects !== undefined)) throw new ValidationError('MapData.dark: exactly one of rects, all');
  if (o.rects === undefined) return;
  if (!Array.isArray(o.rects) || o.rects.length === 0) throw new ValidationError('MapData.dark.rects: expected [[x0, y0, x1, y1], ...]');
  o.rects.forEach((r: unknown, i) => {
    if (!Array.isArray(r) || r.length !== 4 || !r.every(isInt)) throw new ValidationError(`MapData.dark.rects[${i}]: expected [x0, y0, x1, y1]`);
    const [x0, y0, x1, y1] = r as number[];
    cell(`MapData.dark.rects[${i}]`, [x0, y0], width, height);
    cell(`MapData.dark.rects[${i}]`, [x1, y1], width, height);
    if (x1 < x0 || y1 < y0) throw new ValidationError(`MapData.dark.rects[${i}]: an empty rect`);
  });
}

/** The site fields of one map's raw data (shapes only; `validateMapData` calls it). */
export function validateMapSiteFields(data: Rec, width: number, height: number): void {
  if (data.sequences !== undefined) {
    if (!Array.isArray(data.sequences)) throw new ValidationError('MapData.sequences: expected array');
    const ids = new Set<string>();
    data.sequences.forEach((s: unknown, i) => {
      const path = `MapData.sequences[${i}]`;
      const o = object(path, s);
      if (typeof o.id !== 'string' || ids.has(o.id)) throw new ValidationError(`${path}.id: expected a unique string`);
      ids.add(o.id);
      if (typeof o.flag !== 'string') throw new ValidationError(`${path}.flag: expected string`);
      if (!Array.isArray(o.cells) || o.cells.length === 0) throw new ValidationError(`${path}.cells: expected [[x, y], ...]`);
      o.cells.forEach((c: unknown, j) => cell(`${path}.cells[${j}]`, c, width, height));
      for (const k of ['text', 'stepText', 'resetText']) if (o[k] !== undefined) strings(`${path}.${k}`, o[k]);
      if (o.stepFlags !== undefined) {                         // CS-2 fix2 (L26): one display flag per cell
        strings(`${path}.stepFlags`, o.stepFlags);
        if ((o.stepFlags as string[]).length !== o.cells.length) {
          throw new ValidationError(`${path}.stepFlags: expected one flag per cell (${o.cells.length})`);
        }
      }
    });
  }
  if (data.dark !== undefined) darkField(object('MapData.dark', data.dark), width, height);
  if (data.water !== undefined) waterField(object('MapData.water', data.water), width, height);
  if (data.lava !== undefined) waterField(object('MapData.lava', data.lava), width, height, 'lava');   // T0 (CS-L207)
  validateRailFields(data, width, height);                  // CS-3: rails, blinks, mist
  validateWindFields(data, width, height);                  // CS-5: gusts, cracks
  validateTideFields(data);                                 // CS-6: the tide and the flames
  (Array.isArray(data.npcs) ? data.npcs : []).forEach((n: unknown, i) => {
    const o = object(`MapData.npcs[${i}]`, n);
    if (o.placements !== undefined) placementsField(`MapData.npcs[${i}]`, o, width, height);   // CS-7: M10
    if (o.chestGold === undefined) return;
    if (!isInt(o.chestGold) || o.chestGold <= 0) throw new ValidationError(`MapData.npcs[${i}].chestGold: expected a positive integer`);
    if (typeof o.chestFlag !== 'string' || o.chestItem !== undefined) {
      throw new ValidationError(`MapData.npcs[${i}].chestGold: a gold chest has a chestFlag and no chestItem`);
    }
  });
  (Array.isArray(data.inspect) ? data.inspect : []).forEach((c: unknown, i) => inspectFields(`MapData.inspect[${i}]`, object(`MapData.inspect[${i}]`, c)));
}

/** CS-2 fix2 (L28): the compiled water effect: runs [y, x0, x1] on the map, two 15-bit colours. */
function waterField(o: Record<string, unknown>, width: number, height: number, name = 'water'): void {
  if (!Array.isArray(o.rows) || (!o.rows.length && o.patches === undefined)) throw new ValidationError(`MapData.${name}.rows: expected [[y, x0, x1], ...]`);
  o.rows.forEach((r: unknown, i) => {
    if (!Array.isArray(r) || r.length !== 3 || !r.every(isInt) || r[0] < 0 || r[0] >= height || r[1] < 0 || r[1] > r[2] || r[2] >= width) {
      throw new ValidationError(`MapData.${name}.rows[${i}]: expected [y, x0, x1] on the ${width}x${height} map`);
    }
  });
  if (o.patches !== undefined) waterPatches(o.patches, width, height);   // CS-3: the water follows its patches' flags
  for (const k of ['ripple', 'glint']) {
    const v = o[k];
    if (!isInt(v) || v < 0 || v > 0xffffff || ((v >> 16) & 7) !== ((v >> 21) & 7) || ((v >> 8) & 7) !== ((v >> 13) & 7) || (v & 7) !== ((v >> 5) & 7)) {
      throw new ValidationError(`MapData.${name}.${k}: expected a 15-bit colour 0xRRGGBB`);
    }
  }
}

/** D-CS18: the site-only fields a map carries (empty for a map without them). */
export function siteFieldsOf(map: Rec): string[] {
  const out: string[] = SITE_MAP_FIELDS.filter((k) => map[k] !== undefined);
  for (const n of Array.isArray(map.npcs) ? map.npcs as Rec[] : []) {
    for (const k of SITE_NPC_FIELDS) if (n[k] !== undefined) out.push(`npcs.${k}`);
  }
  for (const c of Array.isArray(map.inspect) ? map.inspect as Rec[] : []) {
    for (const k of SITE_INSPECT_FIELDS) if (c[k] !== undefined) out.push(`inspect.${k}`);
  }
  return [...new Set(out)].sort();
}

const DOOR_KINDS = new Set(['world', 'town']);
const MAP_ID = /^(a1|elf|ert|fir|ord|wat|wnd)-[a-z0-9-]+$/;

function door(path: string, v: unknown): SiteDoor {
  const o = object(path, v);
  if (typeof o.kind !== 'string' || !DOOR_KINDS.has(o.kind)) throw new ValidationError(`${path}.kind: expected world or town`);
  for (const k of ['map', 'entrance', 'target', 'targetEntrance']) {
    if (typeof o[k] !== 'string') throw new ValidationError(`${path}.${k}: expected string`);
  }
  if (o.spot !== undefined && typeof o.spot !== 'string') throw new ValidationError(`${path}.spot: expected string`);
  strings(`${path}.reachNeeds`, o.reachNeeds ?? []);
  if (o.vehicle !== undefined && o.vehicle !== 'airship') throw new ValidationError(`${path}.vehicle: expected airship`);
  return o as unknown as SiteDoor;
}

function site(path: string, v: unknown, nums: Set<number>): SiteData {
  const o = object(path, v);
  if (typeof o.id !== 'string' || !/^cs\d\d$/.test(o.id)) throw new ValidationError(`${path}.id: expected cs<nn>`);
  if (!isInt(o.number) || o.id !== `cs${String(o.number).padStart(2, '0')}` || nums.has(o.number)) {
    throw new ValidationError(`${path}.number: expected the id's unique number`);
  }
  nums.add(o.number);
  for (const k of ['name', 'region', 'band']) if (typeof o[k] !== 'string') throw new ValidationError(`${path}.${k}: expected string`);
  // CS-5 (CS-L77): a site may have no boss (the Hermit's Hut, D-CS10); its route then ends at its last chest
  if (o.boss !== undefined && typeof o.boss !== 'string') throw new ValidationError(`${path}.boss: expected string`);
  if (!Array.isArray(o.maps) || o.maps.length === 0) throw new ValidationError(`${path}.maps: expected a list`);
  o.maps.forEach((m: unknown, j) => {
    const mo = object(`${path}.maps[${j}]`, m);
    if (typeof mo.id !== 'string' || !MAP_ID.test(mo.id)) throw new ValidationError(`${path}.maps[${j}].id: expected <rp>-<slug>`);
    if (typeof mo.band !== 'string') throw new ValidationError(`${path}.maps[${j}].band: expected string`);
    if (typeof mo.place !== 'string' || !/^[a-z_]+$/.test(mo.place)) throw new ValidationError(`${path}.maps[${j}].place: expected a place type`);
  });
  if (!Array.isArray(o.doors) || o.doors.length === 0) throw new ValidationError(`${path}.doors: expected at least one door`);
  o.doors.forEach((d: unknown, j) => door(`${path}.doors[${j}]`, d));
  const flags = [...strings(`${path}.needs`, o.needs ?? []), ...strings(`${path}.shortcuts`, o.shortcuts ?? [])];
  for (const e of Array.isArray(o.worldElements) ? o.worldElements as unknown[] : []) {
    const eo = object(`${path}.worldElements[]`, e);
    if (typeof eo.kind !== 'string' || typeof eo.id !== 'string' || typeof eo.map !== 'string') {
      throw new ValidationError(`${path}.worldElements[]: expected {kind, id, map}`);
    }
    if (typeof eo.flag === 'string') flags.push(eo.flag);
  }
  const own = (f: string): boolean => SITE_FLAG.test(f) && f.replace(/^CHEST_/, '').startsWith(`CS${String(o.number).padStart(2, '0')}_`);
  for (const d of o.doors as Rec[]) for (const f of (d.reachNeeds as string[] | undefined) ?? []) flags.push(f);
  const bad = flags.filter((f) => SITE_FLAG.test(f) && !own(f));
  if (bad.length) throw new ValidationError(`${path}: another site's flags ${bad.join(', ')} (D-CS21)`);
  if (!isInt(o.chests) || o.chests < 0) throw new ValidationError(`${path}.chests: expected a count`);
  if (o.bossLevel !== undefined && (!isInt(o.bossLevel) || o.bossLevel < 1 || o.bossLevel > 99)) {
    throw new ValidationError(`${path}.bossLevel: expected a level 1-99`);
  }
  for (const [j, c] of (Array.isArray(o.clues) ? o.clues : o.clues === undefined ? [] : [null]).entries()) {
    const co = object(`${path}.clues[${j}]`, c);
    if (typeof co.map !== 'string' || typeof co.says !== 'string' || (typeof co.npc === 'string') === (typeof co.near === 'string')) {
      throw new ValidationError(`${path}.clues[${j}]: expected {map, npc or near, says, from?}`);
    }
    strings(`${path}.clues[${j}].from`, co.from ?? []);
  }
  return o as unknown as SiteData;
}

/** `assets/data/sites.yaml`: `{sites: [...]}` with unique ids, numbers and map ids. */
export function validateSitesData(data: unknown): SitesData {
  const o = object('sites.yaml', data);
  if (!Array.isArray(o.sites)) throw new ValidationError('sites.yaml: expected sites: [...]');
  const nums = new Set<number>();
  const maps = new Set<string>();
  const sites = o.sites.map((s: unknown, i) => site(`sites[${i}]`, s, nums));
  const bands = o.bands === undefined ? undefined : object('sites.yaml bands', o.bands) as Record<string, SiteBand>;
  for (const [k, b] of Object.entries(bands ?? {})) {
    const bo = object(`bands.${k}`, b);
    strings(`bands.${k}.stages`, bo.stages);
    if (!Array.isArray(bo.gold) || bo.gold.length !== 2 || !bo.gold.every(isInt)) throw new ValidationError(`bands.${k}.gold: expected [lo, hi]`);
    if (!isInt(bo.gearCap) || !isInt(bo.consumableCap)) throw new ValidationError(`bands.${k}: expected gearCap and consumableCap`);
  }
  for (const s of sites) {
    for (const b of [s.band, ...s.maps.map((m) => m.band)]) {
      if (bands && !bands[b]) throw new ValidationError(`sites.yaml: ${s.id} names an unknown band ${b}`);
    }
  }
  for (const s of sites) {
    for (const m of s.maps as SiteMap[]) {
      if (maps.has(m.id)) throw new ValidationError(`sites.yaml: map ${m.id} listed twice`);
      maps.add(m.id);
    }
  }
  return { bands, sites };
}
