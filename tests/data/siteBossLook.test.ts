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

/** The ramps the user's pick names (source colours of the base sheet), pinned. Pass MSR P7 (2026-12-09): re-derived on
 *  the redrawn bases by terminal-fantasy-tools/msr/msr_variants.py (each new colour takes its nearest retired colour's
 *  shift; plan decisions log L12); the comments name the same parts as before. */
const RAMPS: Record<string, string[]> = {
  grave_warden: ['#524242', '#6b5a52', '#846b63', '#9c846b', '#b59c84', '#c6ad94'],   // wrappings + their bands
  fever_wight: ['#181021', '#312129', '#4a3131', '#6b5242'],                                                // the tabard
  deserter_mate: ['#421021', '#730829', '#bd104a'],                                              // the pirate's coat
  grey_alpha: ['#212121', '#292929', '#393931', '#394239', '#424239', '#736352'],                           // the fur, 5 steps (msr-fix L26: re-derived on the smoothed-lunge redraw)
  // CS-2 (the ELF sites; user rulings 2026-12-06)
  barrow_king: ['#181021', '#312129', '#4a3131', '#6b5242', '#9c9c94', '#b5adad'],                          // the tabard + the light greys
  moon_sentinel: ['#313139', '#39424a', '#4a5252', '#5a5a63', '#636b6b', '#6b7373', '#848c84', '#a5ad9c', '#adb5ad', '#d6d6ce', '#de7321', '#f7c663'],                                                                                  // the stone, 9 steps + the eyes
  broodmother: ['#422121', '#522929', '#6b3931', '#7b4a31', '#8c5239', '#9c5a39', '#bd6b42', '#d68442', '#d69c6b'],                                                                                  // the fur + the dark browns
  gloam_gaoler: ['#292131', '#29394a', '#394a63', '#4a5a6b', '#526b7b', '#63738c', '#6b8c9c', '#84a5b5', '#9cbdce', '#b5d6ef'],   // the robes
  // CS-3 (the EARTH sites; the user-approved design sheets 2026-12-08)
  deep_delver: ['#310818', '#522929', '#633131', '#733939', '#7b3131', '#8c3939', '#9c4239', '#a54a42', '#bd5a4a', '#c66b52', '#efa57b'],                                                 // the clay + its dark shades
  plague_magus: ['#101821', '#182131', '#212939', '#293952', '#29425a', '#31526b', '#6b8429', '#737b52', '#94ad31', '#9ca563', '#a5ce18'],                                                                       // the robe + the green glow
  stonegaze: ['#423942', '#525a52', '#6b6b63', '#7b8c73', '#947b4a', '#9c9c8c', '#d6b55a'],                                                                                  // the body + the eyes
  gravemaw: ['#5a3931', '#6b4a39', '#7b5239', '#845a42', '#94634a', '#a56b52', '#b5845a', '#c68c63', '#ce8c94', '#d6946b'],                                                            // the fur + the spots
  // CS-4 (the FIRE sites; the self-approved design sheets 2026-12-09)
  keelmaw: ['#4a2110', '#734a18', '#845221', '#9c6b21', '#ad7b21', '#ad844a', '#c68c29', '#d6ad39', '#d6b563', '#e7c673', '#f7de8c', '#f7e794'],                                                 // the hide + the maw (int-msr L25: re-derived on the redrawn base)
  mistfang: ['#311821', '#522121', '#6b3929', '#944a29', '#b55a31', '#ce9463', '#ef8c39'],                             // the fur, 5 steps (int-msr L25: re-derived on the redrawn base)
  cinderheart: ['#392931', '#522121', '#634a4a', '#6b3129', '#7b635a', '#944231', '#a58484', '#ad5239', '#b53942', '#d65a21', '#d66b5a', '#f77b29', '#ff9c39'],                                                                                  // flame, molten + charred skin (msr-fix2: re-derived on the forward-hammer redraw; L26 before)
  rime_wyrm: ['#522929', '#633929', '#633931', '#7b4a31', '#8c5239', '#a56b4a', '#bd7b4a', '#ce6b5a', '#d69c6b'],                                      // the scales, 14 steps (int-msr L25: re-derived on the redrawn base)
  // CS-5 (the ORDEAL sites; the self-approved design sheets 2026-12-09)
  tempest: ['#526363', '#638484', '#739494', '#84a5a5', '#94b5ad', '#a5bdb5', '#adc6bd', '#b5cec6', '#c6d6ce', '#ceded6', '#d6e7de'],   // the wind bands, 11 steps
  old_talon: ['#314231', '#425239', '#4a6342', '#4a6b42', '#52734a', '#638452', '#6b7b52', '#738c52', '#7b9c63', '#a5ad7b'],                     // the green hide, 10 steps (msr-fix2: re-derived on the wyvern-fix4 redraw (forearms back, HURT recoil); int-cs56 before)
  // CS-6 (the WATER sites; the self-approved design sheets 2026-12-09)
  wreck_naga: ['#314a7b', '#39638c', '#5a7b94', '#427bad', '#739cad', '#4a94bd', '#8cb5c6'],   // the scales, blue to weed green
  mirage_sphinx: ['#7b4a31', '#9c6b42', '#b57b4a', '#c68c5a', '#dea56b'],                     // the lion's hide, sand to dusk violet
  tide_king: ['#212139', '#31426b', '#5a5a9c', '#848cad'],                                     // the scales, blue to coral red
  jarl_hrimgar: ['#4a5252', '#6b7373', '#7b7b84', '#949494', '#a5a59c', '#c6bdb5'],            // the hide, grey to frost blue
  // CS-7 (WIND)
  barrow_thane: ['#292931', '#393942', '#525263', '#73737b', '#8c8c94', '#a5a5ad'],            // the plate, grey to barrow bronze
  gear_colossus: ['#313131', '#42424a', '#4a4a52', '#525a5a', '#63636b', '#6b737b', '#848c8c'], // the iron, to copper
  starseer: ['#394a5a', '#42526b', '#4a6b7b', '#528c94', '#63bdb5', '#94d6ce', '#317373'],      // the hide, teal to star violet
  lord_nocturne: ['#310818', '#520821', '#840831', '#c60821'],                                  // the cloak, crimson to midnight blue
  tusk_king: ['#8c5239', '#a55a42', '#ce6b52', '#de7b63', '#ef9473'],                           // the skin, to frost blue
};
/** CS-3: each boss's fight as its design sheet names it (pinned before its site's maps exist; the map test below
 *  then checks the compiled fights). */
const FIGHTS: Record<string, string[]> = {
  deep_delver: ['deep_delver', 'mummy', 'mummy'], plague_magus: ['plague_magus', 'ghoul', 'ghoul'],
  stonegaze: ['stonegaze', 'cockatrice', 'cockatrice'], gravemaw: ['gravemaw', 'hyenadon', 'hyenadon'],
  // CS-4
  keelmaw: ['keelmaw', 'scorpion', 'scorpion'], mistfang: ['mistfang', 'werewolf', 'werewolf'],
  cinderheart: ['cinderheart', 'pyrolisk', 'pyrolisk'], rime_wyrm: ['rime_wyrm', 'winter_wolf', 'winter_wolf'],
  // CS-5
  tempest: ['tempest', 'gargoyle', 'gargoyle'], old_talon: ['old_talon', 'manticore', 'manticore'],
  // CS-6
  wreck_naga: ['wreck_naga', 'sahagin', 'sahagin'], mirage_sphinx: ['mirage_sphinx', 'cobra', 'cobra'],
  tide_king: ['tide_king', 'sahagin_chief', 'sahagin_chief'], jarl_hrimgar: ['jarl_hrimgar', 'winter_wolf', 'winter_wolf'],
  // CS-7
  barrow_thane: ['barrow_thane', 'ghast', 'ghast'], gear_colossus: ['gear_colossus', 'guardian', 'guardian'],
  starseer: ['starseer', 'bigeyes', 'bigeyes'], lord_nocturne: ['lord_nocturne', 'bloodbones', 'bloodbones'],
  tusk_king: ['tusk_king', 'sabertooth', 'sabertooth'],
};

const BOSSES = ENEMIES.filter((e) => e.baseEnemy);
const is15 = (hex: string): boolean => [1, 3, 5].every((i) => {
  const v = parseInt(hex.slice(i, i + 2), 16);
  return ((v >> 3) << 3 | (v >> 5)) === v;
});
/** int-msr (standing guardrail rule, logged in docs/MONSTER_REGEN_PLAN.md L25): the redrawn fire gigas's 19 frames
 *  (146 x 128 cell, cropped to 143 x 117) fit one 2048 page at 3.4 but not at 3.45 / 3.5, so cinderheart reads at
 *  1.13x (still about 2.7x its pyrolisks' height). */
/** CS-L131 (CS-7, guardrail re-baselined): the Starseer's base deepeyes is a floating sheet (no crop) already at 3;
 *  3.15 and 3.2 overflow a 2048 page, so it reads at 3.1 (1.03x), above its bigeyes escorts by size and look. */
const MIN_K: Record<string, number> = { cinderheart: 1, tempest: 1, starseer: 1.03 };   // msr-fix2 L27: cinderheart at its base's 3 (no hi-res scale over 3 fits one page since the forward-hammer ATTACK); L26: 3.25
/** CS-L78 (CS-5): the Tempest keeps the air elemental's own scale 3 (its V4 layout class, as its base): no hi-res scale
 *  over 3 fits its 17 frames of 162-px cells on one 2048 page, cropped or not; it reads above its 160 px gargoyles
 *  (276 px, 1.73x) by them alone. */
const AT_BASE_SCALE = new Set(['tempest', 'cinderheart']);
/** A4's fallback (despur at tex 1, an integer scale, no crop): msr-fix2 L27, cinderheart's 19 frames fit no hi-res page. */
const TEX1_FALLBACK = new Set(['cinderheart']);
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
  it('the twenty-seven site bosses (A1, ELF, EARTH, FIRE, ORDEAL, WATER and WIND) each have a look', () => {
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
      // pass MSR: a source colour may be drawn only in another pose of the redrawn base (gravemaw's #ce8c94); sand_worm's #ad8c63 is in its attack, hurt and kneel
      const allCols = new Set(Object.keys(ATLAS.sheets[base.sprite!].frames).flatMap((f) => [...idleColours(base.sprite!, f)]));
      for (const src of Object.keys(map)) expect(allCols.has(src), `${src} is a colour of ${base.sprite}`).toBe(true);
      const want = new Set([...baseCols].filter((c) => !(c in map)));
      for (const src of Object.keys(map)) if (baseCols.has(src)) want.add(map[src]);
      expect([...idleColours(boss.sprite!)].sort()).toEqual([...want].sort());
    });

    it(`${boss.id}: at least 1.15x ${base.sprite} (a 0.05 step), smoothed by the EF rule`, () => {
      const v = SCALES[boss.sprite!];
      expect(typeof v).toBe('object');
      const e = v as Exclude<Scale, number>;
      expect(e.tex).toBe(TEX1_FALLBACK.has(boss.sprite!) ? 1 : e.scale);
      expect(e.smooth).toContain('despur');
      const k = e.scale / scaleOf(base.sprite!);
      expect(k).toBeGreaterThanOrEqual(MIN_K[boss.sprite!] ?? 1.15);
      expect(k).toBeLessThanOrEqual(1.8);             // CS-2 ruling: big enough to read above its escorts, not a fixed 1.2x
      expect(Math.round(e.scale * 20)).toBeCloseTo(e.scale * 20, 6);
      if (!AT_BASE_SCALE.has(boss.sprite!)) expect(e.scale).not.toBe(3);   // exactly 3 would leave the tier layout rule
      const sheet = ATLAS.sheets[boss.sprite!];
      expect(sheet).toMatchObject(TEX1_FALLBACK.has(boss.sprite!) ? { scale: e.scale } : { scale: e.scale, texScale: e.tex });
      // CS-L69: a sheet too big for one 2048 page at its scale is `crop: true` (monster_hires.crop_sheet: the cell cut
      // to its frames' union box, the bottom rows kept), so its cell is the base's or inside it
      if (TEX1_FALLBACK.has(boss.sprite!)) expect(sheet.texScale).toBeUndefined();   // the base's uncropped cell, at tex 1
      else if (e.crop) {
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
