/**
 * CS-2 fix (the user's ruling 2026-12-07): the matched texture sets of the Classic site place types, the user's own
 * ChatGPT renders cut by `assets-src/gen/cs2_tex_cut.py` into `gen/approved/town/cs2_textures`. The sheet rebuilds
 * byte for byte from the tracked renders; every texture is 15-bit, at most 16 colours (a set at most 32) and wraps on
 * its tiling axes; a place type with a set takes its ceiling, face, floor and ground 2 from it and its rubble decals.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { compiled, sourceRaw } from '../helpers/sitesRepo.js';

type Piece = { seam_x?: number; seam_y?: number; colours?: number };
type Meta = { materials: Record<string, [number, number, number, number]>; cells: string[][];
  sets: Record<string, { place: string; palette: number; pieces: Record<string, Piece> }> };
const META = JSON.parse(readFileSync('assets-src/gen/approved/town/cs2_textures.json', 'utf-8')) as Meta;
const SITES = parse(readFileSync('assets/data/sites.yaml', 'utf-8')) as { sites: { maps: { id: string; place: string }[] }[] };

describe('CS-2 fix: the matched texture sets', () => {
  // int-cs3: one pack per file (the CS-3 sheet's rebuild is in siteTexturesCs3.test.ts), so the two rebuilds run in
  // parallel workers: together they took 79 s in one file, over the fast tier's 90 s guard under load
  it('the sheet rebuilds from the tracked renders (cs2_tex_cut.py --pack cs2 --check)', () => {
    expect(execFileSync('python3', ['-I', 'assets-src/gen/cs2_tex_cut.py', '--pack', 'cs2', '--check'], { encoding: 'utf-8' })).toContain('OK');
  });

  it('every texture is 15-bit, within its colour budget, and wraps', () => {
    const img = readRgbaPng('assets-src/gen/approved/town/cs2_textures.png');
    for (const [name, [x0, y0, w, h]] of Object.entries(META.materials)) {
      for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) {
        for (let c = 0; c < 3; c++) {
          const v = img.data[(y * img.width + x) * 4 + c];
          expect(((v >> 3) << 3) | (v >> 5), `${name} (${x}, ${y})`).toBe(v);
        }
      }
    }
    for (const s of Object.values(META.sets)) {
      expect(s.palette).toBeLessThanOrEqual(32);
      for (const [n, p] of Object.entries(s.pieces)) {
        if (p.colours !== undefined) expect(p.colours, n).toBeLessThanOrEqual(16);
        if (p.seam_x !== undefined) expect(p.seam_x, `${n} x`).toBeLessThanOrEqual(1.25);
        if (p.seam_y !== undefined) expect(p.seam_y, `${n} y`).toBeLessThanOrEqual(1.25);
      }
    }
  });

  for (const set of Object.values(META.sets)) {
    it(`${set.place}: its maps are built from the set, with its rubble decals`, () => {
      const maps = SITES.sites.flatMap((x) => x.maps).filter((m) => m.place === set.place).map((m) => m.id);
      expect(maps.length).toBeGreaterThan(0);
      for (const id of maps) {
        const m = (sourceRaw(id) as { materials: Record<string, { from: string }> }).materials;
        // CS art: the house pack draws its boards as `_` (floor_char) and its bare earth, ground 2, as `-`
        const floorMat = set.place === 'house' ? ['floor', 'floor_stone'] : ['floor_stone', null];
        if (floorMat[1]) expect(m[floorMat[1]].from, `${id} ${floorMat[1]}`).toBe(`cs2t_${set.place}_ground2`);
        for (const [mat, piece] of [['in_wall_top', 'ceiling'], ['in_wall_face', 'face'], [floorMat[0] as string, 'floor']]) {
          expect(m[mat].from, `${id} ${mat}`).toBe(`cs2t_${set.place}_${piece}`);
        }
        expect((sourceRaw(id) as { edge_blend: { rubble?: string } }).edge_blend.rubble).toBe(`cs2t_${set.place}_rubble`);
        expect(compiled(id).id).toBe(id);
      }
      expect(META.cells.flat()).toContain(`cs2t_${set.place}_rubble_a_0_0`);
    });
  }
});
