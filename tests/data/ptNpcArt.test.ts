/**
 * Pass PT (docs/PLAYTEST_ART_PLAN.md 6.3): the user-rendered NPC field sheets (ChatGPT renders imported by
 * assets-src/gen/field_user.py from assets-src/gen/user_art/): provenance, format, size bands, the walk, the broom's
 * hop, and the 2x field atlas; where the maps place them (PT-5: every sheet placed, the user's approval recorded, the
 * per-town variety cap of plan 5.5, Arylon in Cornelia, Matoya's brooms).
 */
import { describe, it, expect } from 'vitest';
import { createHash } from 'node:crypto';
import { readdirSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { readRgbaPng } from '../helpers/pngAlpha.js';

type Recipe = { file: string; sha256: string; band: 'adult' | 'old' | 'child' | 'broom' | 'dwarf' | 'small' | 'tall';
  walk?: string };
const recipes = parse(readFileSync('assets-src/gen/field_user.yaml', 'utf-8')) as Record<string, Recipe>;
// the hero classes' walk sheets (pass CFP) share field_user.yaml; this file covers the NPC sheets, the classes are
// tests/data/classFieldSheets.test.ts's
const CLASS_IDS = new Set((parse(readFileSync('assets/data/classes.yaml', 'utf-8')) as { id: string }[]).map((c) => c.id));
// NPC sheets imported after the PT batch have their own tests: the keep's bat (it hovers; tests/data/keepBats.test.ts)
// NPU (user ruling 2026-12-07): the 26 Bedrock NPC sheets redrawn by the user in ChatGPT (two per image)
const NPU = ['bahamut', 'dr_unne', 'dragon_elder', 'dragon_guard', 'dragon_hatchling', 'dragon_matron', 'dragon_sage', 'dragon_youth', 'dwarf_child', 'dwarf_elder', 'dwarf_guard', 'dwarf_miner', 'dwarf_nerrick', 'dwarf_smith', 'dwarf_trader', 'dwarf_woman', 'fairy', 'luf_citizen_f', 'luf_citizen_m', 'luf_senator', 'mermaid', 'robot_ancient', 'robot_sentry', 'sage_earth', 'sage_flame', 'sage_star'];
// playtest fix 4 (CS-L194): the Ice Cavern's two ice-cutters, self-approved 2026-12-11
const ICE_CUTTERS = ['ice_cutter_brannoc', 'ice_cutter_hesk'];
// and the tunnel's giant (CS-L351, a cutscene actor never placed on a map; tests/systems/cutsceneStage.test.ts)
const LATER_NPCS = new Set(['bat', 'luf_scholar', 'luf_youth', 'luf_matron', 'queen', 'giant']);
const IDS = Object.keys(recipes).filter((id) => !CLASS_IDS.has(id) && !LATER_NPCS.has(id));
const meta = (id: string) => JSON.parse(readFileSync(`assets-src/gen/approved/${id}/field.json`, 'utf-8')) as {
  backend: string; source: { file: string; sha256: string }; grid: number[]; bottom_row: number; rows: string[];
  frames: string[]; flip_rows: string[]; walk?: string; cut: { lift?: number[] }; approved: string | null;
  user_review: string | null };
const atlas = JSON.parse(readFileSync('assets/sprites/characters-ai.json', 'utf-8')) as {
  sheets: Record<string, { x: number; y: number }>; cell: number[]; cols: number; fieldScale: number };
const legacy = JSON.parse(readFileSync('assets/sprites/characters.json', 'utf-8')) as { sheets: Record<string, unknown> };
const BANDS = { adult: [84, 92], old: [80, 88], child: [50, 58], broom: [56, 72], dwarf: [64, 74], small: [58, 68],
  tall: [86, 95] } as const;   // NPU (2026-12-07): the dwarves, the hatchling and fairy, the dragon-kin
/** PX.OUTLINE, the house outline colour (assets-src/gen/pixelize.py): the one colour off the 15-bit grid */
const OUTLINE = [6, 4, 10];

/** the opaque px of the 48x96 cell (row r, column c): [x, y, r, g, b] */
const pngs = new Map<string, ReturnType<typeof readRgbaPng>>();
function cell(id: string, r: number, c: number): number[][] {
  if (!pngs.has(id)) pngs.set(id, readRgbaPng(`assets-src/gen/approved/${id}/field.png`));
  const png = pngs.get(id)!;
  const out: number[][] = [];
  for (let y = 0; y < 96; y++) for (let x = 0; x < 48; x++) {
    const i = ((r * 96 + y) * png.width + c * 48 + x) * 4;
    if (png.data[i + 3] > 0) out.push([x, y, png.data[i], png.data[i + 1], png.data[i + 2]]);
  }
  return out;
}

describe('PT: the user-rendered field sheets', () => {
  it('there are 51 recipes (PT: 12 townsfolk, 7 elves, the broom, the dancer; NPU: the 26 former Bedrock NPCs; CS-7: the mammoth; playtest fix 4: the two ice-cutters; CS-L340: the false king)', () => {
    expect(IDS.sort()).toEqual([...NPU, 'boy', 'broom', 'dancer', 'elf_child', 'elf_elder', 'elf_guard', 'elf_mage',
      'elf_man', 'elf_prince', 'elf_woman', 'false_king', 'girl', 'healer', 'ice_cutter_brannoc', 'ice_cutter_hesk', 'labourer', 'mammoth', 'old_woman', 'pilgrim', 'pirate_crew', 'sailor',
      'scholar', 'sea_captain', 'townsman', 'young_woman'].sort());
  });

  it.each(IDS)('%s: backend user, its tracked render matches the recorded sha256', (id) => {
    const m = meta(id);
    const sha = createHash('sha256').update(readFileSync(`assets-src/gen/${recipes[id].file}`)).digest('hex');
    expect([m.backend, m.source]).toEqual(['user', { file: recipes[id].file, sha256: recipes[id].sha256 }]);
    expect(sha).toBe(recipes[id].sha256);
  });

  it.each(IDS)('%s: 144 x 288, 48 x 96 cells, rows down / up / left unflipped, binary alpha, <= 16 colours', (id) => {
    const m = meta(id);
    expect([m.grid, m.bottom_row, m.rows, m.frames, m.flip_rows]).toEqual([[48, 96], 93, ['down', 'up', 'left'],
      ['stand', 'step_left', 'step_right'], []]);
    const png = readRgbaPng(`assets-src/gen/approved/${id}/field.png`);
    expect([png.width, png.height]).toEqual([144, 288]);
    // TS2-6: every pixel is checked as before; the offenders are collected and asserted once (an expect per pixel
    // cost about 20 s of the file's 22)
    const colours = new Set<string>();
    const badAlpha: number[] = [];
    const off15: string[] = [];
    for (let i = 0; i < png.data.length; i += 4) {
      if (png.data[i + 3] !== 0 && png.data[i + 3] !== 255) badAlpha.push(png.data[i + 3]);
      if (png.data[i + 3] === 0) continue;
      const rgb = [png.data[i], png.data[i + 1], png.data[i + 2]];
      colours.add(rgb.join());
      if (rgb.join() !== OUTLINE.join() && rgb.some((v) => v !== (((v >> 3) << 3) | (v >> 5)))) off15.push(`${id} ${rgb}`);
    }
    expect(badAlpha, `${id} alpha not 0 / 255`).toEqual([]);
    expect(off15, `${id} colours off the 15-bit grid`).toEqual([]);
    expect(colours.size).toBeLessThanOrEqual(16);
    expect(colours.has(OUTLINE.join())).toBe(true);
  });

  it.each(IDS)('%s: every cell drawn, inside its cell with a 1 px side margin, stands on row 93, height in band', (id) => {
    const [lo, hi] = BANDS[recipes[id].band];
    for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) {
      const px = cell(id, r, c);
      expect(px.length, `${id} ${r},${c}`).toBeGreaterThan(0);
      const xs = px.map((p) => p[0]);
      const ys = px.map((p) => p[1]);
      expect(Math.min(...xs)).toBeGreaterThanOrEqual(1);
      expect(Math.max(...xs)).toBeLessThanOrEqual(46);
      if (c === 0) expect(Math.max(...ys), `${id} row ${r} stand feet`).toBe(93);
      const h = Math.max(...ys) - Math.min(...ys) + 1;
      expect(h, `${id} ${r},${c} height`).toBeGreaterThanOrEqual(lo);
      expect(h, `${id} ${r},${c} height`).toBeLessThanOrEqual(hi);
    }
  });

  it.each(IDS)('%s: walks: in each row the three frames differ', (id) => {
    for (let r = 0; r < 3; r++) {
      const [a, b, c] = [0, 1, 2].map((k) => JSON.stringify(cell(id, r, k)));
      expect(new Set([a, b, c]).size, `${id} row ${r}`).toBe(3);
    }
  });

  it('the broom hops: walk hop, its hop frames lifted >= 3 px off row 93', () => {
    const m = meta('broom');
    expect(m.walk).toBe('hop');
    for (let r = 0; r < 3; r++) {
      const low = Math.max(...cell('broom', r, 1).map((p) => p[1]));
      expect(low, `row ${r}`).toBeLessThanOrEqual(90);
    }
    expect(IDS.filter((id) => recipes[id].walk === 'hop')).toEqual(['broom']);
  });

  it.each(IDS)('%s: in the 2x field atlas and the 1x legacy atlas (its Look)', (id) => {
    expect(atlas.sheets[id]).toBeDefined();
    // LM5's two and the Ice Cavern's ice-cutters (playtest fix 4) have no 1x Look
    if (!['fairy', 'mermaid', ...ICE_CUTTERS].includes(id)) expect(legacy.sheets[id]).toBeDefined();
  });
});

type MapNpc = { id: string; sprite: string; tint?: string; wander?: boolean; showIf?: string; hideIf?: string };
const MAPS = 'assets/maps/ai';
const mapNpcs = (m: string) => ((parse(readFileSync(`${MAPS}/${m}.yaml`, 'utf-8')) as { npcs?: MapNpc[] }).npcs ?? [])
  .filter((n) => n.sprite !== 'chest');
const allMaps = readdirSync(MAPS).filter((f) => f.endsWith('.yaml') && f !== 'index.yaml').map((f) => f.replace(/\.yaml$/, ''));
/** plan 5.5: the outdoor town maps and the uniform sheets exempt from the per-town cap */
const TOWNS = ['cornelia', 'pravoka', 'elfheim', 'melmond', 'crescent', 'onrac', 'gaia', 'lufenia'];
const UNIFORMS = new Set(['guard', 'elf_guard', 'dwarf_guard', 'pirate_crew']);


describe('PT-5: where the maps place the new sheets', () => {
  it.each(IDS)('%s: placed at least once, and approved by the user', (id) => {
    expect(allMaps.some((m) => mapNpcs(m).some((n) => n.sprite === id)), id).toBe(true);
    const m = meta(id);
    expect(m.approved).toBe(NPU.includes(id) ? '2026-12-07' : id === 'mammoth' ? '2026-12-10'
      : ICE_CUTTERS.includes(id) ? '2026-12-11' : id === 'false_king' ? '2026-12-12' : '2026-11-26');
    expect(m.user_review).toBeTruthy();
  });

  it.each(TOWNS)('%s: no sheet but the uniforms on more than 3 of its people', (town) => {
    const count = new Map<string, number>();
    for (const n of mapNpcs(town)) count.set(n.sprite, (count.get(n.sprite) ?? 0) + 1);
    const over = [...count].filter(([s, k]) => !UNIFORMS.has(s) && k > 3);
    expect(over).toEqual([]);
  });

  it('Cornelia has Arylon the dancer (amendment A2): sprite dancer, untinted, standing still, two lines', () => {
    const n = mapNpcs('cornelia').find((x) => x.id === 'cornelia_dancer') as MapNpc & { dialog: { text: string[] }[] };
    expect([n.sprite, n.tint, n.wander, n.showIf, n.hideIf]).toEqual(['dancer', undefined, undefined, undefined, undefined]);
    expect(n.dialog.map((d) => d.text[0])).toEqual([
      "Arylon: The princess is home! I'll dance till my shoes wear through.",
      "Arylon: I'm Arylon, and I dance. The square needs a little joy while the princess is gone."]);
    expect(allMaps.flatMap((m) => mapNpcs(m).filter((x) => x.sprite === 'dancer'))).toHaveLength(1);
  });

  it("Matoya's three brooms are brooms (untinted, still wandering)", () => {
    const brooms = mapNpcs('matoya-cave').filter((n) => n.id.startsWith('broom_'));
    expect(brooms.map((n) => [n.id, n.sprite, n.tint, n.wander])).toEqual([1, 2, 3].map((k) =>
      [`broom_${k}`, 'broom', undefined, true]));
  });
});
