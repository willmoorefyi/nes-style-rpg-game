/**
 * Pass CS site-boss looks (docs/CLASSIC_SITES_PLAN.md D-CS8, CS-L30; user ruling 2026-12-06, option A+C): each site
 * boss wears a palette variant of its base enemy's sheet (assets-src/gen/monsters.yaml `variants`: one or two ramps
 * moved, every colour 15-bit) at about 1.2x the base's display scale, smoothed by the EF rule (despur and a Scale2x
 * texture at tex = scale). The atlas idle frame of each variant holds exactly the base's colours with the listed ramp
 * swapped, so nothing outside the ramps changed.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { EnemyData } from '../../src/types/index.js';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { layoutInput } from '../helpers/atlasFrames.js';
import { formationFits } from '../../src/scenes/battle/EnemyLayoutAi.js';
import { compiled, SITES } from '../helpers/sitesRepo.js';

const read = <T>(f: string): T => parse(readFileSync(f, 'utf-8')) as T;
const ENEMIES = read<EnemyData[]>('assets/data/enemies.yaml');
const SPECS = read<Array<{ id: string; variants?: Array<{ id: string; map?: Record<string, string> }> }>>('assets-src/gen/monsters.yaml');
type Scale = number | { scale: number; tex: number; smooth?: string[] };
const SCALES = read<Record<string, Scale>>('assets-src/gen/monster_scale.yaml');
interface Sheet { cell: [number, number]; frames: Record<string, [number, number]>; page: number; scale?: number; texScale?: number }
const ATLAS = JSON.parse(readFileSync('assets/sprites/monsters-ai.json', 'utf-8')) as {
  scale: number; pages: Array<{ file: string }>; sheets: Record<string, Sheet> };

/** The ramps the user's pick names (source colours of the base sheet), pinned. */
const RAMPS: Record<string, string[]> = {
  grave_warden: ['#847363', '#94846b', '#a5947b', '#b5a58c', '#c6b59c', '#5a4a4a', '#735a5a'],   // wrappings + their bands
  fever_wight: ['#524239', '#635242', '#312129'],                                                // the tabard
  deserter_mate: ['#421021', '#730829', '#bd104a'],                                              // the pirate's coat
  grey_alpha: ['#290831', '#212121', '#292929', '#313131', '#5a4a42'],                           // the fur, 5 steps
};

const BOSSES = ENEMIES.filter((e) => e.baseEnemy);
const is15 = (hex: string): boolean => [1, 3, 5].every((i) => {
  const v = parseInt(hex.slice(i, i + 2), 16);
  return ((v >> 3) << 3 | (v >> 5)) === v;
});
const scaleOf = (id: string): number => {
  const v = SCALES[id];
  return v === undefined ? ATLAS.scale : typeof v === 'number' ? v : v.scale;
};
const pages = new Map<number, ReturnType<typeof readRgbaPng>>();
function idleColours(id: string): Set<string> {
  const s = ATLAS.sheets[id];
  const t = s.texScale ?? 1;
  if (!pages.has(s.page)) pages.set(s.page, readRgbaPng(`assets/sprites/${ATLAS.pages[s.page].file}`));
  const img = pages.get(s.page)!;
  const [fx, fy] = s.frames.idle;
  const x0 = Math.round(fx * t), y0 = Math.round(fy * t);
  const w = Math.ceil(s.cell[0] * t - 1e-9), h = Math.ceil(s.cell[1] * t - 1e-9);
  const out = new Set<string>();
  for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) {
    const i = (y * img.width + x) * 4;
    if (img.data[i + 3] === 0) continue;
    out.add(`#${[0, 1, 2].map((k) => img.data[i + k].toString(16).padStart(2, '0')).join('')}`);
  }
  return out;
}

describe('site-boss looks (option A+C)', () => {
  it('the four A1 site bosses each have a look', () => {
    expect(BOSSES.map((e) => e.id).sort()).toEqual(Object.keys(RAMPS).sort());
  });

  for (const boss of BOSSES) {
    const base = ENEMIES.find((e) => e.id === boss.baseEnemy)!;
    it(`${boss.id}: its own variant sheet of ${base.sprite}, only the listed ramps moved, every colour 15-bit`, () => {
      expect(boss.sprite).toBe(boss.id);
      const variant = SPECS.find((m) => m.id === base.sprite)?.variants?.find((v) => v.id === boss.sprite);
      expect(variant?.map, `${base.sprite} has a variant ${boss.sprite}`).toBeDefined();
      const map = variant!.map!;
      expect(Object.keys(map).sort()).toEqual([...RAMPS[boss.id]].sort());
      for (const [src, dst] of Object.entries(map)) {
        expect(is15(src) && is15(dst), `${src} -> ${dst}`).toBe(true);
        expect(Object.keys(map), `${dst} is not also a source (no chained swap)`).not.toContain(dst);
      }
      const baseCols = idleColours(base.sprite!);
      for (const src of Object.keys(map)) expect(baseCols.has(src), `${src} is a colour of ${base.sprite}`).toBe(true);
      const want = new Set([...baseCols].filter((c) => !(c in map)));
      for (const src of Object.keys(map)) if (baseCols.has(src)) want.add(map[src]);
      expect([...idleColours(boss.sprite!)].sort()).toEqual([...want].sort());
    });

    it(`${boss.id}: about 1.2x ${base.sprite} (a 0.05 step), smoothed by the EF rule`, () => {
      const v = SCALES[boss.sprite!];
      expect(typeof v).toBe('object');
      const e = v as Exclude<Scale, number>;
      expect(e.tex).toBe(e.scale);
      expect(e.smooth).toContain('despur');
      const k = e.scale / scaleOf(base.sprite!);
      expect(k).toBeGreaterThanOrEqual(1.15);
      expect(k).toBeLessThanOrEqual(1.25);
      expect(e.scale).not.toBe(3);                    // exactly 3 would leave the tier layout rule
      expect(ATLAS.sheets[boss.sprite!]).toMatchObject({ scale: e.scale, texScale: e.tex, cell: ATLAS.sheets[base.sprite!].cell });
    });
  }

  it('each boss fight (the boss and its two escorts) fits the battle area at the new scales (formationFits)', () => {
    const fights = SITES.sites.flatMap((site) => site.maps.flatMap((m) => compiled(m.id).scriptedEncounters ?? [])
      .filter((f) => f.flag === site.boss));
    expect(fights.map((f) => f.enemyIds[0]).sort()).toEqual(BOSSES.map((e) => e.id).sort());
    for (const f of fights) {
      expect(f.enemyIds).toHaveLength(3);
      expect(formationFits(f.enemyIds.map(layoutInput)), f.enemyIds.join(', ')).toBe(true);
    }
  });
});
