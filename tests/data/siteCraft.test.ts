/**
 * CS-2 fix (the user's playtest of sites 5 and 6, 2026-12-07; lessons L13-L19 of docs/CLASSIC_SITES_PLAN.md 18): the
 * construction rules of every site map, on every site of every wave.
 * - L13 a secret door is drawn on the real wall: its closed piece is only its seam, its open piece only its doorway;
 * - L14 every prop kind is lying or standing, and a lying prop blocks every cell it covers;
 * - L15 a flag-driven prop is drawn whole on the below layer: nothing of the above layer over a patch's cells;
 * - L16 a multi-cell interactive prop answers from any walkable cell facing one of its cells;
 * - L17 every wall face has a wall top directly above it (with every patch on too);
 * - L18, L19 every site map is painted with the face phase from each run's top and its place type's edges made in code
 *   (E1-E6; the painter's own selftests, `site_paint.py` and `site_edges_selftest.py`, check the pixels).
 * Each rule has a RED fixture.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { WalkingMode } from '../../src/entities/WalkingMode.js';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { BUILT_MAP_IDS, compiled, sourceRaw } from '../helpers/sitesRepo.js';

type Obj = { type?: string; x: number; y: number; parts?: (string | null)[][]; behind_rows?: number; above_rows?: number; on_wall?: boolean };
type Patch = { id: string; flag: string; cells: [number, number][]; ground?: string; objects?: Obj[] };
type Edges = { ground2: string; kerb?: boolean; soft?: boolean; foam?: string };
type Src = { ground: string; objects?: Obj[]; patches?: Patch[]; face_phase?: string; edge_blend?: Edges };
const PROPS = JSON.parse(readFileSync('assets-src/tools/layouts/sites/site_props.json', 'utf-8')) as
  { kinds: Record<string, { parts: string[] }>; poses: Record<string, 'lying' | 'floor' | 'standing'> };
const EDGES = Object.values((JSON.parse(readFileSync('assets-src/tools/layouts/sites/site_places.json', 'utf-8')) as
  { types: Record<string, { edges: Edges }> }).types).map((t) => t.edges);
const SHEET = JSON.parse(readFileSync('assets-src/gen/approved/town/cs2_sites.json', 'utf-8')) as
  { pieces: Record<string, { at: [number, number]; cells: [number, number] }> };
const IDS = [...BUILT_MAP_IDS].sort();       // the sites' maps and the converted classic dungeons' (CS-L196)
const walk = new WalkingMode();

const kindOf = (o: Obj): string | null => {
  const first = (o.parts ?? []).flat().find((p): p is string => !!p);
  if (!first) return null;
  const grid = first.replace(/(_\d+)+$/, '');
  return grid !== first ? grid : first.replace(/_(top|bottom)$/, '');
};
const cellsOf = (o: Obj): [number, number][] => (o.parts ?? []).flatMap((r, j) => r.flatMap((p, i) => (p ? [[o.x + i, o.y + j] as [number, number]] : [])));
const decos = (s: Src): Obj[] => (s.objects ?? []).filter((o) => o.type === 'deco');

/** The pose problems of a source: unclassified kinds, lying props with a walk-behind row. */
function poseErrors(src: Src): string[] {
  const out: string[] = [];
  for (const o of decos(src)) {
    const k = kindOf(o);
    if (!k) continue;
    if (!PROPS.poses[k]) out.push(`${k} has no pose`);
    else if (PROPS.poses[k] !== 'standing' && !o.on_wall && ((o.behind_rows ?? 1) !== 0 && (o.parts?.length ?? 0) > 1 || o.above_rows)) {
      out.push(`${PROPS.poses[k]} ${k} at (${o.x}, ${o.y}) can be walked behind`);
    }
  }
  return out;
}

/** The face cells (`F`) with no wall top (`W`) or face directly above them. */
function faceErrors(ground: string): string[] {
  const g = ground.replace(/\n$/, '').split('\n');
  const out: string[] = [];
  g.forEach((row, y) => [...row].forEach((c, x) => {
    if (c === 'F' && (y === 0 || !'WF'.includes(g[y - 1][x]))) out.push(`(${x}, ${y})`);
  }));
  return out;
}

/** The ground with every patch on. */
function patched(src: Src): string {
  const g = src.ground.replace(/\n$/, '').split('\n').map((r) => [...r]);
  for (const p of src.patches ?? []) for (const [x, y] of p.cells) if (p.ground) g[y][x] = p.ground;
  return g.map((r) => r.join('')).join('\n');
}

const opaqueShare = (piece: string): number => {
  const img = readRgbaPng('assets-src/gen/approved/town/cs2_sites.png');
  const { at: [cx, cy], cells: [w, h] } = SHEET.pieces[piece];
  let n = 0;
  for (let y = cy * 48; y < (cy + h) * 48; y++) for (let x = cx * 48; x < (cx + w) * 48; x++) if (img.data[(y * img.width + x) * 4 + 3]) n++;
  return n / (w * h * 48 * 48);
};

describe('CS-2 fix: the site construction rules', () => {
  it('L13: a secret door is its seam on the real wall (closed) and its doorway only (open)', () => {
    expect(opaqueShare('lamp_seam_closed')).toBeGreaterThan(0);
    expect(opaqueShare('lamp_seam_closed')).toBeLessThan(0.12);
    expect(opaqueShare('lamp_seam_open')).toBeLessThan(0.6);
    expect(opaqueShare('king_door_closed')).toBeGreaterThan(0.6);    // RED-ish: a drawn door is not an overlay
  });

  for (const id of IDS) {
    const src = sourceRaw(id) as unknown as Src;
    it(`${id}: poses, solid flag props, faces under a wall top, the painting options`, () => {
      expect(poseErrors(src)).toEqual([]);
      const flagged = new Set((src.patches ?? []).flatMap((p) => p.cells.map(([x, y]) => `${x},${y}`)));
      for (const o of [...decos(src), ...(src.patches ?? []).flatMap((p) => p.objects ?? [])]) {
        if ((o.parts?.length ?? 0) < 2 || o.on_wall) continue;
        const touches = cellsOf(o).some(([x, y]) => flagged.has(`${x},${y}`));
        if (touches) expect(o.behind_rows, `${kindOf(o)} at (${o.x}, ${o.y})`).toBe(0);
      }
      expect(faceErrors(src.ground)).toEqual([]);
      expect(faceErrors(patched(src))).toEqual([]);
      expect(src.face_phase).toBe('band_top');
      expect(EDGES).toContainEqual(src.edge_blend);      // its place type's edge options (L19)
    });

    it(`${id}: lying props block every cell; multi-cell props answer from every side; no above art over a patch`, () => {
      const m = compiled(id);
      const col = new CollisionMap(m, () => false);
      const insp = new Set((m.inspect ?? []).map((c) => `${c.x},${c.y}`));
      const gated = new Set((m.keyItemGates ?? []).map((g) => `${g.x},${g.y}`));     // a gate closes its cell (the well)
      const interactive = new Set(Object.values(PROPS.kinds).flatMap((k) => k.parts));
      for (const o of decos(src)) {
        const k = kindOf(o);
        if (!k || o.on_wall) continue;
        const cs = cellsOf(o);
        if (PROPS.poses[k] === 'lying') {
          for (const [x, y] of cs) expect(col.isWalkable(x, y, walk) && !gated.has(`${x},${y}`), `lying ${k} (${x}, ${y})`).toBe(false);
        }
        if (cs.length < 2 || !interactive.has(k)) continue;
        for (const [x, y] of cs) {
          if (col.isWalkable(x, y, walk)) continue;
          const faced = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => col.isWalkable(x + dx, y + dy, walk)
            && !cs.some(([u, v]) => u === x + dx && v === y + dy));
          if (faced) expect(insp.has(`${x},${y}`), `${k} at (${x}, ${y}) answers`).toBe(true);
        }
      }
      const art = (m as unknown as { art: { chunk: number; above: (string | null)[]; tile: number } }).art;
      const cols = Math.ceil(m.width / art.chunk);
      for (const p of m.patches ?? []) {
        for (const [x, y] of p.cells) {
          const k = Math.floor(y / art.chunk) * cols + Math.floor(x / art.chunk);
          const f = art.above[k];
          if (!f || !existsSync(f)) continue;
          const img = readRgbaPng(f);
          const ox = (x % art.chunk) * art.tile, oy = (y % art.chunk) * art.tile;
          let any = false;
          for (let yy = oy; yy < oy + art.tile && !any; yy++) for (let xx = ox; xx < ox + art.tile; xx++) {
            if (img.data[(yy * img.width + xx) * 4 + 3]) { any = true; break; }
          }
          expect(any, `above art over ${p.id} (${x}, ${y})`).toBe(false);
        }
      }
    });
  }

  it('RED: an unclassified kind, a lying coffin walked behind, a face under the floor are all caught', () => {
    const src: Src = { ground: '---\nFFF\n---\n', objects: [{ type: 'deco', x: 0, y: 0, parts: [['ar_sealed_coffin_0_0'], ['ar_sealed_coffin_1_0']] },
      { type: 'deco', x: 2, y: 0, parts: [['cs9_mystery_0_0']] }] };
    expect(poseErrors(src)).toEqual(['lying ar_sealed_coffin at (0, 0) can be walked behind', 'cs9_mystery has no pose']);
    expect(faceErrors(src.ground)).toEqual(['(0, 1)', '(1, 1)', '(2, 1)']);
    expect(faceErrors('WWW\nFFF\n---\n')).toEqual([]);
  });

  it('L18, L19: the site painter keeps its pixel rules (run phase, face cut, E1-E6 in place, 15-bit, window-equal)', () => {
    expect(execFileSync('python3', ['-I', 'assets-src/tools/site_paint.py'], { encoding: 'utf-8' })).toContain('OK');
  });
});
