/**
 * CS-3: the EARTH sites' matched texture sets, cut by `assets-src/gen/cs2_tex_cut.py --pack cs3` into
 * `gen/approved/town/cs3_textures` (split out of siteTextures.test.ts at int-cs3 so the two packs' rebuilds run in
 * parallel). The sheet rebuilds byte for byte; every texture is 15-bit and within its colour budget; each place type
 * takes its set.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { sourceRaw } from '../helpers/sitesRepo.js';

type Piece = { seam_x?: number; seam_y?: number; colours?: number };
type Meta = { materials: Record<string, [number, number, number, number]>; cells: string[][];
  sets: Record<string, { place: string; palette: number; pieces: Record<string, Piece> }> };
const SITES = parse(readFileSync('assets/data/sites.yaml', 'utf-8')) as { sites: { maps: { id: string; place: string }[] }[] };

type Piece3 = Piece & { repair_x?: { before: number }; repair_y?: { before: number }; value?: number };
const META3 = JSON.parse(readFileSync('assets-src/gen/approved/town/cs3_textures.json', 'utf-8')) as Meta & {
  sets: Record<string, { place: string; palette: number; pieces: Record<string, Piece3> }> };
/** The pack sheet's own materials (CS-3: the clay sink as ground, `cs3t_mine_clay`). */
const SITES3 = JSON.parse(readFileSync('assets-src/gen/approved/town/cs3_sites.json', 'utf-8')) as { materials?: Record<string, number[]> };
const PLACES3 = JSON.parse(readFileSync('assets-src/tools/layouts/sites/site_places.json', 'utf-8')) as {
  types: Record<string, { floors: string[]; walls: string[]; edges: { rubble?: string; ground2?: string } }> };
/** The plan's seam limit for the CS-3 sets (RESULTS.md: the CS-2 1.25 failed most pieces with no hard seam on the
 *  tiled previews): a piece over 1.4 before the importer's repair must have been repaired, and the repair kept only
 *  when it helped. The residuals are recorded for the user's review, not gated (the tiled previews show no hard seam). */
const SEAM_REPAIR = 1.4;

describe('CS-3: the EARTH sites\' matched texture sets', () => {
  it('the sheet rebuilds from the tracked renders (cs2_tex_cut.py --pack cs3 --check)', () => {
    expect(execFileSync('python3', ['-I', 'assets-src/gen/cs2_tex_cut.py', '--pack', 'cs3', '--check'], { encoding: 'utf-8' })).toContain('OK');
  });

  it('every texture is 15-bit and within its colour budget; every seam over 1.4 was repaired, never made worse', () => {
    const img = readRgbaPng('assets-src/gen/approved/town/cs3_textures.png');
    const off: string[] = [];
    for (const [name, [x0, y0, w, h]] of Object.entries(META3.materials)) {
      for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) {
        for (let c = 0; c < 3; c++) {
          const v = img.data[(y * img.width + x) * 4 + c];
          if ((((v >> 3) << 3) | (v >> 5)) !== v) off.push(`${name} (${x}, ${y})`);
        }
      }
    }
    expect(off.slice(0, 5)).toEqual([]);
    for (const s of Object.values(META3.sets)) {
      expect(s.palette).toBeLessThanOrEqual(32);
      for (const [n, p] of Object.entries(s.pieces)) {
        if (p.colours !== undefined) expect(p.colours, n).toBeLessThanOrEqual(16);
        for (const axis of ['x', 'y'] as const) {
          const seam = p[`seam_${axis}`], rep = p[`repair_${axis}`];
          if (seam === undefined) continue;
          if (seam > SEAM_REPAIR) expect(rep, `${s.place} ${n} ${axis} ${seam}`).toBeDefined();
          if (rep) expect(seam, `${s.place} ${n} ${axis}`).toBeLessThanOrEqual(rep.before);
        }
      }
    }
  });

  it('the sunken temple\'s near-black pool is lifted x1.5 (logged), as the grove\'s was', () => {
    const temple = Object.values(META3.sets).find((s) => s.place === 'sunken_temple')!;
    expect(temple.pieces.water.value).toBe(1.5);
  });

  for (const place of ['mine', 'millrace', 'undercroft', 'fen', 'sunken_temple']) {
    it(`${place}: its place type takes the set (ceiling, face, floor, ground 2, rubble decals), and its maps use it`, () => {
      const t = PLACES3.types[place];
      expect(t.walls).toEqual([`cs3t_${place}_ceiling`, `cs3t_${place}_face`]);
      expect(t.floors.slice(0, 2)).toEqual([`cs3t_${place}_floor`, `cs3t_${place}_ground2`]);
      expect(t.edges).toMatchObject({ ground2: '_', rubble: `cs3t_${place}_rubble` });
      for (const m of [...t.walls, ...t.floors]) expect(META3.materials[m] ?? SITES3.materials?.[m], m).toBeDefined();
      expect(META3.cells.flat()).toContain(`cs3t_${place}_rubble_a_0_0`);
      const maps = SITES.sites.flatMap((x) => x.maps).filter((m) => m.place === place).map((m) => m.id);
      for (const id of maps) {                     // the sites are built in CS-3-S; until then no map names the type
        const mats = (sourceRaw(id) as { materials: Record<string, { from: string }> }).materials;
        for (const [mat, piece] of [['in_wall_top', 'ceiling'], ['in_wall_face', 'face'], ['floor_stone', 'floor']]) {
          expect(mats[mat].from, `${id} ${mat}`).toBe(`cs3t_${place}_${piece}`);
        }
      }
    });
  }

  it('the fen\'s boardwalk has its turned deck for a north-south run (the kit\'s bridge_v)', () => {
    const [, , w, h] = META3.materials.cs3t_fen_bridge;
    expect(META3.materials.cs3t_fen_bridge_v.slice(2)).toEqual([h, w]);
  });
});
