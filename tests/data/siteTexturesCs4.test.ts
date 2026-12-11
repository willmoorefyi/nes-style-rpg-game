/**
 * CS-4: the FIRE sites' matched texture sets, cut by `assets-src/gen/cs2_tex_cut.py --pack cs4` into
 * `gen/approved/town/cs4_textures` (five sets, the Drive jobs `cs4-tex-*`). The sheet rebuilds byte for byte; every
 * texture is 15-bit and within its colour budget; every seam over 1.4 was repaired and never made worse (the CS-3
 * rule); each place type takes its set and every CS-4 map uses it.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { sourceRaw } from '../helpers/sitesRepo.js';

type Piece = { seam_x?: number; seam_y?: number; colours?: number; repair_x?: { before: number }; repair_y?: { before: number } };
type Meta = { materials: Record<string, [number, number, number, number]>; cells: string[][];
  sets: Record<string, { place: string; palette: number; pieces: Record<string, Piece> }> };
const META = JSON.parse(readFileSync('assets-src/gen/approved/town/cs4_textures.json', 'utf-8')) as Meta;
const SITES = parse(readFileSync('assets/data/sites.yaml', 'utf-8')) as { sites: { maps: { id: string; place: string }[] }[] };
const PLACES = JSON.parse(readFileSync('assets-src/tools/layouts/sites/site_places.json', 'utf-8')) as {
  types: Record<string, { floors: string[]; walls: string[]; edges: { rubble?: string; ground2?: string } }> };
const SEAM_REPAIR = 1.4;
const PLACES4 = ['keel', 'mistwood', 'glen', 'glen_home', 'ember', 'frost'];   // glen_home: round 4, CS-L175

describe('CS-4: the FIRE sites\' matched texture sets', () => {
  it('the sheet rebuilds from the tracked renders (cs2_tex_cut.py --pack cs4 --check)', () => {
    expect(execFileSync('python3', ['-I', 'assets-src/gen/cs2_tex_cut.py', '--pack', 'cs4', '--check'], { encoding: 'utf-8' })).toContain('OK');
  });

  it('every texture is 15-bit and within its colour budget; every seam over 1.4 was repaired, never made worse', () => {
    const img = readRgbaPng('assets-src/gen/approved/town/cs4_textures.png');
    const off: string[] = [];
    for (const [name, [x0, y0, w, h]] of Object.entries(META.materials)) {
      for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) {
        for (let c = 0; c < 3; c++) {
          const v = img.data[(y * img.width + x) * 4 + c];
          if ((((v >> 3) << 3) | (v >> 5)) !== v) off.push(`${name} (${x}, ${y})`);
        }
      }
    }
    expect(off.slice(0, 5)).toEqual([]);
    expect(Object.values(META.sets).map((s) => s.place).sort()).toEqual([...PLACES4].sort());
    for (const s of Object.values(META.sets)) {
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

  for (const place of PLACES4) {
    it(`${place}: its place type takes the set (ceiling, face, floor, ground 2, rubble decals), and its maps use it`, () => {
      const t = PLACES.types[place];
      expect(t.walls).toEqual([`cs4t_${place}_ceiling`, `cs4t_${place}_face`]);
      expect(t.floors.slice(0, 2)).toEqual([`cs4t_${place}_floor`, `cs4t_${place}_ground2`]);
      expect(t.edges).toMatchObject({ ground2: '_', rubble: `cs4t_${place}_rubble` });
      for (const m of [...t.walls, ...t.floors]) expect(META.materials[m], m).toBeDefined();
      expect(META.cells.flat()).toContain(`cs4t_${place}_rubble_a_0_0`);
      const maps = SITES.sites.flatMap((x) => x.maps).filter((m) => m.place === place).map((m) => m.id);
      expect(maps.length, place).toBeGreaterThan(0);
      for (const id of maps) {
        const mats = (sourceRaw(id) as { materials: Record<string, { from: string }> }).materials;
        for (const [mat, piece] of [['in_wall_top', 'ceiling'], ['in_wall_face', 'face'], ['floor_stone', 'floor']]) {
          expect(mats[mat].from, `${id} ${mat}`).toBe(`cs4t_${place}_${piece}`);
        }
      }
    });
  }
});
