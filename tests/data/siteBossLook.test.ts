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
type Scale = number | { scale: number; tex: number; smooth?: string[]; crop?: boolean };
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
  // CS-2 (the ELF sites; user rulings 2026-12-06)
  barrow_king: ['#312129', '#524239', '#635242', '#949494', '#a5a5a5'],                          // the tabard + the light greys
  moon_sentinel: ['#292939', '#39424a', '#4a525a', '#5a5a63', '#636b6b', '#737b7b', '#848c8c', '#949494', '#a5ada5',
    '#de8c39'],                                                                                  // the stone, 9 steps + the eyes
  broodmother: ['#734231', '#8c5239', '#944221', '#9c6339', '#bd6b39', '#ce8c5a', '#291818', '#422121', '#4a2929',
    '#633931'],                                                                                  // the fur + the dark browns
  gloam_gaoler: ['#182942', '#29394a', '#394a63', '#4a5a73', '#5a6b84', '#6b8c9c', '#84a5bd', '#9cc6d6'],   // the robes
  // CS-3 (the EARTH sites; the user-approved design sheets 2026-12-08)
  deep_delver: ['#733131', '#7b3939', '#8c4242', '#9c4242', '#a54a42', '#b55a4a', '#bd6352', '#c66b5a', '#e7a584',
    '#422129', '#522931', '#5a3139', '#632931'],                                                 // the clay + its dark shades
  plague_magus: ['#101821', '#182131', '#212939', '#293952', '#29425a', '#31526b', '#6b8429', '#737b52', '#94ad31',
    '#9ca563', '#a5ce18'],                                                                       // the robe + the green glow
  stonegaze: ['#313139', '#424242', '#4a5252', '#52635a', '#636b63', '#6b7b6b', '#738473', '#8c9484', '#7b6b31',
    '#bda54a'],                                                                                  // the body + the eyes
  gravemaw: ['#6b4a31', '#ad7b5a', '#bd8c63', '#ce9463', '#ce9c6b', '#523931', '#634239', '#735242', '#845a42',
    '#846352', '#94634a', '#9c6b52'],                                                            // the fur + the spots
  // CS-4 (the FIRE sites; the self-approved design sheets 2026-12-09)
  keelmaw: ['#4a2918', '#634221', '#7b5221', '#946b29', '#ad8429', '#ad8c63', '#bd8c29', '#c69431', '#d6ad39',
    '#d6b539', '#e7c67b', '#f7e794', '#ffc6c6'],                                                 // the hide + the maw
  mistfang: ['#391821', '#6b3929', '#9c5231', '#c67339', '#e78439'],                             // the fur, 5 steps
  cinderheart: ['#ffa539', '#ef7b21', '#d65a21', '#9c5239', '#5a3129', '#310808', '#292931', '#4a4242', '#5a5a5a',
    '#947b7b'],                                                                                  // flame, molten + charred skin
  rime_wyrm: ['#312118', '#523131', '#5a3931', '#6b4231', '#7b4a39', '#7b524a', '#8c5a39', '#946b52', '#9c6b42',
    '#ad734a', '#ad7b5a', '#c68c5a', '#c69c73', '#e7ce9c'],                                      // the scales, 14 steps
};
/** CS-3: each boss's fight as its design sheet names it (pinned before its site's maps exist; the map test below
 *  then checks the compiled fights). */
const FIGHTS: Record<string, string[]> = {
  deep_delver: ['deep_delver', 'mummy', 'mummy'], plague_magus: ['plague_magus', 'ghoul', 'ghoul'],
  stonegaze: ['stonegaze', 'cockatrice', 'cockatrice'], gravemaw: ['gravemaw', 'hyenadon', 'hyenadon'],
  // CS-4
  keelmaw: ['keelmaw', 'scorpion', 'scorpion'], mistfang: ['mistfang', 'werewolf', 'werewolf'],
  cinderheart: ['cinderheart', 'pyrolisk', 'pyrolisk'], rime_wyrm: ['rime_wyrm', 'winter_wolf', 'winter_wolf'],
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
function idleColours(id: string, frame = 'idle'): Set<string> {
  const s = ATLAS.sheets[id];
  const t = s.texScale ?? 1;
  if (!pages.has(s.page)) pages.set(s.page, readRgbaPng(`assets/sprites/${ATLAS.pages[s.page].file}`));
  const img = pages.get(s.page)!;
  const [fx, fy] = s.frames[frame];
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
  it('the sixteen site bosses (A1, ELF, EARTH and FIRE) each have a look', () => {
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
      // a source colour may be one of the base's key poses only (sand_worm's #ad8c63 is in its attack, hurt and kneel)
      const baseCols = new Set(['idle', 'attack', 'hurt', 'kneel'].filter((f) => ATLAS.sheets[base.sprite!].frames[f])
        .flatMap((f) => [...idleColours(base.sprite!, f)]));
      for (const src of Object.keys(map)) expect(baseCols.has(src), `${src} is a colour of ${base.sprite}`).toBe(true);
      const idle = idleColours(base.sprite!);
      const want = new Set([...idle].filter((c) => !(c in map)));
      for (const src of Object.keys(map)) if (idle.has(src)) want.add(map[src]);
      expect([...idleColours(boss.sprite!)].sort()).toEqual([...want].sort());
    });

    it(`${boss.id}: at least 1.15x ${base.sprite} (a 0.05 step), smoothed by the EF rule`, () => {
      const v = SCALES[boss.sprite!];
      expect(typeof v).toBe('object');
      const e = v as Exclude<Scale, number>;
      expect(e.tex).toBe(e.scale);
      expect(e.smooth).toContain('despur');
      const k = e.scale / scaleOf(base.sprite!);
      expect(k).toBeGreaterThanOrEqual(1.15);
      expect(k).toBeLessThanOrEqual(1.8);             // CS-2 ruling: big enough to read above its escorts, not a fixed 1.2x
      expect(Math.round(e.scale * 20)).toBeCloseTo(e.scale * 20, 6);
      expect(e.scale).not.toBe(3);                    // exactly 3 would leave the tier layout rule
      const sheet = ATLAS.sheets[boss.sprite!];
      expect(sheet).toMatchObject({ scale: e.scale, texScale: e.tex });
      // CS-L69: a sheet too big for one 2048 page at its scale is `crop: true` (monster_hires.crop_sheet: the cell cut
      // to its frames' union box, the bottom rows kept), so its cell is the base's or inside it
      if (e.crop) {
        const bc = ATLAS.sheets[base.sprite!].cell;
        expect(sheet.cell[0] <= bc[0] && sheet.cell[1] <= bc[1], `${sheet.cell} inside ${bc}`).toBe(true);
      } else expect(sheet.cell).toEqual(ATLAS.sheets[base.sprite!].cell);
    });
  }

  it('each boss fight (the boss and its two escorts) fits the battle area at the new scales (formationFits)', () => {
    const fights = SITES.sites.flatMap((site) => site.maps.flatMap((m) => compiled(m.id).scriptedEncounters ?? [])
      .filter((f) => f.flag === site.boss));
    const ids = fights.map((f) => f.enemyIds[0]);
    expect(BOSSES.map((e) => e.id).filter((b) => !ids.includes(b)).every((b) => b in FIGHTS)).toBe(true);   // CS-3: maps to come
    for (const f of fights) if (f.enemyIds[0] in FIGHTS) expect(f.enemyIds).toEqual(FIGHTS[f.enemyIds[0]]);
    for (const f of [...fights, ...Object.values(FIGHTS).map((enemyIds) => ({ enemyIds }))]) {
      expect(f.enemyIds).toHaveLength(3);
      expect(formationFits(f.enemyIds.map(layoutInput)), f.enemyIds.join(', ')).toBe(true);
    }
  });

  it('each boss reads above its escorts: its idle stands at least 10 % taller on screen than the tallest escort (CS-2 ruling)', () => {
    const tall = (id: string): number => {
      const sprite = ENEMIES.find((e) => e.id === id)!.sprite!;
      const box = (ATLAS.sheets[sprite] as Sheet & { idleBox: [number, number, number, number] }).idleBox;
      return (box[3] - box[1] + 1) * scaleOf(sprite);
    };
    const fights = SITES.sites.flatMap((site) => site.maps.flatMap((m) => compiled(m.id).scriptedEncounters ?? [])
      .filter((f) => f.flag === site.boss));
    for (const f of [...fights, ...Object.values(FIGHTS).map((enemyIds) => ({ enemyIds }))]) {
      const [boss, ...escorts] = f.enemyIds;
      expect(tall(boss), `${boss} over ${escorts.join(', ')}`).toBeGreaterThanOrEqual(1.1 * Math.max(...escorts.map(tall)));
    }
  });
});
