/**
 * Classic pass T0 (CS-L204, CS-L208): the main-quest dungeons' matched texture sets, one pack per dungeon family
 * (`assets-src/gen/tex_packs/cl_*.json`, the user's ChatGPT renders cut by `cs2_tex_cut.py --pack cl_<pack>` into
 * `gen/approved/town/cl_<pack>_textures`, materials `clt_<place>_<piece>`). Every sheet rebuilds byte for byte (the
 * packs checked in parallel); every texture is 15-bit and within its colour budget; every seam over 1.4 was repaired
 * and never made worse (the CS-3 rule); each place type of site_places.d/classic.json takes its set, its kit
 * (site_places_classic.py) draws it, and every converted classic map of that type (CLASSIC_MAPS) uses it.
 */
import { execFile } from 'node:child_process';
import { readdirSync, readFileSync } from 'node:fs';
import { promisify } from 'node:util';
import { beforeAll, describe, expect, it } from 'vitest';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { CLASSIC_MAPS, sourceRaw } from '../helpers/sitesRepo.js';
import { sitePlaces } from '../helpers/siteRegistry.js';

type Piece = { seam_x?: number; seam_y?: number; colours?: number; repair_x?: { before: number }; repair_y?: { before: number } };
type Meta = { materials: Record<string, [number, number, number, number]>; cells: string[][];
  sets: Record<string, { place: string; palette: number; pieces: Record<string, Piece> }> };
type Pack = { pack: string; sheet: string; prefix: string };
const PACKS = readdirSync('assets-src/gen/tex_packs').filter((f) => f.startsWith('cl_') && f.endsWith('.json')).sort()
  .map((f) => JSON.parse(readFileSync(`assets-src/gen/tex_packs/${f}`, 'utf-8')) as Pack);
const PLACES = sitePlaces<{ types: Record<string, { floors: string[]; walls: string[]; edges: { rubble?: string; ground2?: string } }> }>();
const CLASSIC_TYPES = Object.keys((JSON.parse(readFileSync('assets-src/tools/layouts/sites/site_places.d/classic.json', 'utf-8')) as
  { types: Record<string, unknown> }).types).sort();
const SEAM_REPAIR = 1.4;
const run = promisify(execFile);
const checks: Record<string, string> = {};

beforeAll(async () => {
  await Promise.all(PACKS.map(async (p) => {
    const { stdout } = await run('python3', ['-I', 'assets-src/gen/cs2_tex_cut.py', '--pack', p.pack, '--check'], { encoding: 'utf-8' });
    checks[p.pack] = stdout;
  }));
}, 120_000);

describe('classic pass T0: the main-quest dungeons\' matched texture sets', () => {
  it('twelve packs, every classic place type in exactly one of them', () => {
    expect(PACKS.length).toBe(12);
    const placed = PACKS.flatMap((p) => Object.values((JSON.parse(readFileSync(`assets-src/gen/approved/town/${p.sheet}.json`, 'utf-8')) as Meta).sets)
      .map((s) => s.place)).sort();
    expect(placed).toEqual(CLASSIC_TYPES);
  });

  for (const p of PACKS) {
    describe(p.pack, () => {
      const meta = JSON.parse(readFileSync(`assets-src/gen/approved/town/${p.sheet}.json`, 'utf-8')) as Meta;

      it('rebuilds from its tracked render(s)', () => {
        expect(checks[p.pack]).toContain('OK');
      });

      it('15-bit, within its colour budget, every seam over 1.4 repaired and never worse', () => {
        const img = readRgbaPng(`assets-src/gen/approved/town/${p.sheet}.png`);
        const off: string[] = [];
        for (const [name, [x0, y0, w, h]] of Object.entries(meta.materials)) {
          for (let y = y0; y < y0 + h; y += 3) for (let x = x0; x < x0 + w; x += 3) {
            for (let c = 0; c < 3; c++) {
              const v = img.data[(y * img.width + x) * 4 + c];
              if ((((v >> 3) << 3) | (v >> 5)) !== v) off.push(`${name} (${x}, ${y})`);
            }
          }
        }
        expect(off.slice(0, 5)).toEqual([]);
        for (const s of Object.values(meta.sets)) {
          expect(s.palette).toBeLessThanOrEqual(32);
          for (const [n, q] of Object.entries(s.pieces)) {
            if (q.colours !== undefined) expect(q.colours, n).toBeLessThanOrEqual(16);
            for (const axis of ['x', 'y'] as const) {
              const seam = q[`seam_${axis}`], rep = q[`repair_${axis}`];
              if (seam === undefined) continue;
              if (seam > SEAM_REPAIR) expect(rep, `${n} ${axis} ${seam}`).toBeDefined();
              if (rep) expect(seam, `${n} ${axis}`).toBeLessThanOrEqual(rep.before);
            }
          }
        }
      });

      for (const place of Object.values(meta.sets).map((s) => s.place)) {
        it(`${place}: the type takes the set, and every converted map of the type uses it`, () => {
          const t = PLACES.types[place];
          expect(t, place).toBeDefined();
          expect(t.walls.slice(0, 2)).toEqual([`clt_${place}_ceiling`, `clt_${place}_face`]);
          expect(t.floors.slice(0, 2)).toEqual([`clt_${place}_floor`, `clt_${place}_ground2`]);
          expect(t.edges.rubble).toBe(`clt_${place}_rubble`);
          for (const m of [...t.walls, ...t.floors].filter((n) => n.startsWith('clt_'))) expect(meta.materials[m], m).toBeDefined();
          expect(meta.cells.flat()).toContain(`clt_${place}_rubble_a_0_0`);
          for (const id of CLASSIC_MAPS.filter((m) => m.place === place).map((m) => m.id)) {
            const mats = (sourceRaw(id) as { materials: Record<string, { from: string }> }).materials;
            // the Citadel (CS-L281, the tranche C review): its set's ceiling is the floor's pale gridded marble, so
            // its rock is the dark grid-free slate `temple_wall_top`, listed among the citadel type's walls
            expect(mats.in_wall_top.from, `${id} ceiling`).toBe(place === 'citadel' ? 'temple_wall_top' : `clt_${place}_ceiling`);
            // Cardia Deep (CS-L269, tranche C's brief): the warrens take the set, the dragon village keeps its own
            // theme_dragon wall face, so the map's face is `drg_wall`
            expect(mats.in_wall_face.from, `${id} face`).toBe(id === 'cardia-deep' ? 'drg_wall' : `clt_${place}_face`);
          }
        });
      }
    });
  }
});
