/**
 * CS-1 fix (docs/CLASSIC_SITES_PLAN.md, implementation log CS-L22): an opened wall reads as a carved passage. For
 * every site map, each floor-opening patch has a companion `<id>_face` patch on the same flag whose cells are exactly
 * the wall tops `Grid.faces(2)` turns into faces on the grid with the opening applied (up to 2 `W` above each opened
 * cell, stopping at a non-`W` cell), drawn as `F`; and the face cells block exactly as the wall tops did.
 */
import { describe, expect, it } from 'vitest';
import { patchedTerrain, baseTerrain } from '../../src/systems/fieldRules.js';
import { compiled, BUILT_MAP_IDS, sourceRaw } from '../helpers/sitesRepo.js';

type Patch = { id: string; flag: string; ground: string; cells: [number, number][] };
const FLOORS = '-_%+=';

function expectedFaces(rows: string[], p: Patch): string[] {
  const g = rows.map((r) => [...r]);
  for (const [x, y] of p.cells) g[y][x] = p.ground;
  const out: string[] = [];
  for (const [x, y] of p.cells) {
    for (const k of [1, 2]) {
      if (y - k < 0 || g[y - k][x] !== 'W') break;
      out.push(`${x},${y - k}`);
    }
  }
  return out.sort();
}

describe('site openings show their wall faces', () => {
  for (const id of [...BUILT_MAP_IDS].sort()) {
    it(`${id}`, () => {
      const src = sourceRaw(id);
      const rows = (src.ground as string).replace(/\n$/, '').split('\n');
      const patches = (src.patches as Patch[] | undefined) ?? [];
      const map = compiled(id);
      for (const p of patches.filter((q) => FLOORS.includes(q.ground) && !q.id.endsWith('_face'))) {
        const want = expectedFaces(rows, p);
        const face = patches.find((q) => q.id === `${p.id}_face`);
        expect((face?.cells ?? []).map(([x, y]) => `${x},${y}`).sort(), `${p.id}'s faces`).toEqual(want);
        if (!face) continue;
        expect(face.flag).toBe(p.flag);
        expect(face.ground).toBe('F');
        for (const [x, y] of face.cells) {
          expect(patchedTerrain(map, x, y, new Set([p.flag]))).toBe(baseTerrain(map, x, y));   // collision unchanged
        }
      }
    });
  }
});
