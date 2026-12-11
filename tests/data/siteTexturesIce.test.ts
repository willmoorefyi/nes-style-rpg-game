/**
 * Playtest fix 4 (ice-cavern, CS-L190, CS-L196): the Ice Cavern's matched texture set, the user's ChatGPT render cut by
 * `assets-src/gen/cs2_tex_cut.py --pack ice` into `gen/approved/town/ice_textures` (place type `ice_cave`), and its
 * prop pack `gen/approved/town/ice_props` (`gen/ice_art_cut.py`). Both sheets rebuild byte for byte; every texture is
 * 15-bit and within its colour budget; every seam over 1.4 was repaired and never made worse (the CS-3 rule); the place
 * type takes the set and every converted classic map of that type uses it.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { CLASSIC_MAPS, sourceRaw } from '../helpers/sitesRepo.js';

type Piece = { seam_x?: number; seam_y?: number; colours?: number; repair_x?: { before: number }; repair_y?: { before: number } };
type Meta = { materials: Record<string, [number, number, number, number]>; cells: string[][];
  sets: Record<string, { place: string; palette: number; pieces: Record<string, Piece> }> };
const META = JSON.parse(readFileSync('assets-src/gen/approved/town/ice_textures.json', 'utf-8')) as Meta;
const PLACES = JSON.parse(readFileSync('assets-src/tools/layouts/sites/site_places.json', 'utf-8')) as {
  types: Record<string, { floors: string[]; walls: string[]; edges: { rubble?: string; ground2?: string } }> };
const SEAM_REPAIR = 1.4;
const PLACE = 'ice_cave';

describe('playtest fix 4: the Ice Cavern\'s matched texture set and prop pack', () => {
  it('both sheets rebuild from the tracked renders (cs2_tex_cut.py --pack ice --check, ice_art_cut.py --check)', () => {
    expect(execFileSync('python3', ['-I', 'assets-src/gen/cs2_tex_cut.py', '--pack', 'ice', '--check'], { encoding: 'utf-8' })).toContain('OK');
    expect(execFileSync('python3', ['-I', 'assets-src/gen/ice_art_cut.py', '--check'], { encoding: 'utf-8' })).toContain('OK');
  });

  it('every texture is 15-bit and within its colour budget; every seam over 1.4 was repaired, never made worse', () => {
    const img = readRgbaPng('assets-src/gen/approved/town/ice_textures.png');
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
    expect(Object.values(META.sets).map((s) => s.place)).toEqual([PLACE]);
    for (const s of Object.values(META.sets)) {
      expect(s.palette).toBeLessThanOrEqual(32);
      for (const [n, p] of Object.entries(s.pieces)) {
        if (p.colours !== undefined) expect(p.colours, n).toBeLessThanOrEqual(16);
        for (const axis of ['x', 'y'] as const) {
          const seam = p[`seam_${axis}`], rep = p[`repair_${axis}`];
          if (seam === undefined) continue;
          if (seam > SEAM_REPAIR) expect(rep, `${n} ${axis} ${seam}`).toBeDefined();
          if (rep) expect(seam, `${n} ${axis}`).toBeLessThanOrEqual(rep.before);
        }
      }
    }
  });

  it('ice_cave takes the set (ceiling, face, floor, ground 2, rubble decals), and every Ice Cavern floor uses it', () => {
    const t = PLACES.types[PLACE];
    expect(t.walls).toEqual([`icet_${PLACE}_ceiling`, `icet_${PLACE}_face`]);
    expect(t.floors.slice(0, 2)).toEqual([`icet_${PLACE}_floor`, `icet_${PLACE}_ground2`]);
    expect(t.edges).toMatchObject({ ground2: '+', rubble: `icet_${PLACE}_rubble` });
    for (const m of [...t.walls, ...t.floors]) expect(META.materials[m], m).toBeDefined();
    expect(META.cells.flat()).toContain(`icet_${PLACE}_rubble_a_0_0`);
    const maps = CLASSIC_MAPS.filter((m) => m.place === PLACE).map((m) => m.id);
    expect(maps).toEqual(['ice-cavern-b1', 'ice-cavern-b2', 'ice-cavern-b3']);
    for (const id of maps) {
      const mats = (sourceRaw(id) as { materials: Record<string, { from: string }> }).materials;
      for (const [mat, piece] of [['in_wall_top', 'ceiling'], ['in_wall_face', 'face'], ['floor_stone', 'floor'], ['carpet', 'ground2']]) {
        expect(mats[mat].from, `${id} ${mat}`).toBe(`icet_${PLACE}_${piece}`);
      }
    }
  });
});
