/**
 * CS-2 fix2 (the user's playtest round 3, 2026-12-07; lessons L21-L27 of docs/CLASSIC_SITES_PLAN.md 18): the site
 * construction rules added by the round, on every site map's source (with every patch on, too):
 * - L21 no odd cell: a single cell of a second ground (`_`, `+`) with none of its own kind beside it is under a prop;
 *   a rubble cell (`%`) is painted as the floor it lies in, with a rubble decal (E7);
 * - L22 an opened secret door (a lamp seam, a false wall) is a carved passage: its patch draws nothing in the opening;
 * - L23 no face run is a single row (every wall over a floor is a wall top over a 2-row face);
 * - L24 a wall prop belongs to one face of one wall: its cells have walkable neighbours only on the side it faces (below
 *   its foot), the wall behind and beside it solid, so nothing reaches it from the back or an adjoining room;
 * - L25 no wall top stands on the floor with no face below it, unless a prop is drawn over it (a web);
 * - L27 no unexplained teleport: every transition inside the map is drawn (a stair, a shaft, a hole) or has a cue
 *   (an inspect cell on or beside it), and a site has no same-map transition but a chute's mouth or a stair.
 * Each rule has a RED fixture.
 */
import { describe, expect, it } from 'vitest';
import { BUILT_MAP_IDS, sourceRaw } from '../helpers/sitesRepo.js';

type Obj = { type?: string; x: number; y: number; parts?: (string | null)[][]; on_wall?: boolean };
type Patch = { id: string; flag: string; cells: [number, number][]; ground?: string; objects?: Obj[] };
type Src = { id?: string; ground: string; objects?: Obj[]; patches?: Patch[]; transitions?: { x: number; y: number; targetMap: string }[];
  inspect?: { x: number; y: number }[]; materials?: Record<string, { from: string }>; edge_blend?: { rubble?: string } };
const IDS = [...BUILT_MAP_IDS].sort();       // the sites' maps and the converted classic dungeons' (CS-L196)
const OPEN = new Set([...'-_%+=≈']);

const rows = (ground: string): string[][] => ground.replace(/\n$/, '').split('\n').map((r) => [...r]);
const covered = (s: Src): Set<string> => new Set((s.objects ?? []).flatMap((o) => (o.parts ?? [])
  .flatMap((r, j) => r.flatMap((p, i) => (p ? [`${o.x + i},${o.y + j}`] : [])))));
function withPatches(s: Src): string[][] {
  const g = rows(s.ground);
  for (const p of s.patches ?? []) for (const [x, y] of p.cells) if (p.ground) g[y][x] = p.ground;
  return g;
}

/** L21: odd cells. */
export function oddCells(s: Src): string[] {
  const g = rows(s.ground);
  const cov = covered(s);
  const out: string[] = [];
  const m = s.materials ?? {};
  const rubbleOk = !!s.edge_blend?.rubble && !!m.rubble && [m.floor_stone?.from, m.floor?.from].includes(m.rubble.from);
  g.forEach((row, y) => row.forEach((c, x) => {
    if (c === '%' && !rubbleOk) out.push(`rubble (${x}, ${y}) is its own tile, not the floor with a decal`);
    if (c !== '_' && c !== '+') return;
    const nb = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([dx, dy]) => g[y + dy]?.[x + dx]);
    if (!nb.includes(c) && !cov.has(`${x},${y}`)) out.push(`odd ${c} (${x}, ${y})`);
  }));
  return out;
}

/** L23, L25: 1-row faces and loose wall tops. */
export function wallFaults(g: string[][], cov: Set<string>): string[] {
  const out: string[] = [];
  g.forEach((row, y) => row.forEach((c, x) => {
    const up = g[y - 1]?.[x], down = g[y + 1]?.[x];
    // CS-6 (CS-L105): a face cell drawn over by a doorway's art (the Oasis's doorways, their foot cut into the face) is its head
    if (c === 'F' && up !== 'F' && down !== 'F' && !cov.has(`${x},${y}`)) out.push(`1-row face (${x}, ${y})`);
    if (c === 'W' && down !== undefined && OPEN.has(down) && down !== '≈' && !cov.has(`${x},${y}`)) out.push(`loose wall top (${x}, ${y})`);
  }));
  return out;
}

/** L24: the wall props reached from a side they do not face (a walkable cell above, beside, or below an upper row). */
export function wallPropFaults(s: Src, g: string[][]): string[] {
  const walk = (x: number, y: number): boolean => ['-', '_', '%', '+', '='].includes(g[y]?.[x] ?? 'W');
  const out: string[] = [];
  const patched = new Set((s.patches ?? []).flatMap((p) => p.cells.map(([x, y]) => `${x},${y}`)));
  for (const o of (s.objects ?? []).filter((q) => q.on_wall)) {
    const all = (o.parts ?? []).flatMap((r, j) => r.flatMap((p, i) => (p ? [[o.x + i, o.y + j] as const] : [])));
    if (all.some(([x, y]) => patched.has(`${x},${y}`))) continue;      // a door, a seam, a web across a way: crossed
    const cs = all.filter(([x, y]) => 'WF'.includes(s.ground.split('\n')[y]?.[x] ?? ''));   // its cells on the wall
    const own = new Set(all.map(([x, y]) => `${x},${y}`));
    const foot = Math.max(...all.map(([, y]) => y));
    for (const [x, y] of cs) {
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, -1], [0, 1]]) {
        const [u, v] = [x + dx, y + dy];
        if (own.has(`${u},${v}`) || !walk(u, v) || (dy === 1 && y === foot)) continue;
        out.push(`${String(o.parts?.[0]?.[0]).replace(/(_\d+)+$/, '')} (${o.x}, ${o.y}) reached from (${u}, ${v})`);
      }
    }
  }
  return [...new Set(out)];
}

/** L27: transitions inside the map with nothing drawn and no cue. */
export function teleports(s: Src): string[] {
  const g = rows(s.ground);
  const cov = covered(s);
  const cue = new Set((s.inspect ?? []).map((c) => `${c.x},${c.y}`));
  return (s.transitions ?? []).filter((t) => t.y > 0 && t.x > 0 && t.y < g.length - 1 && t.x < g[0].length - 1)
    .filter((t) => !cov.has(`${t.x},${t.y}`) && ![[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => cue.has(`${t.x + dx},${t.y + dy}`)))
    .map((t) => `${t.targetMap} at (${t.x}, ${t.y})`);
}

describe('CS-2 fix2: the site construction rules of round 3', () => {
  for (const id of IDS) {
    const s = sourceRaw(id) as unknown as Src;
    it(`${id}: no odd cells, open secret doors empty, 2-row faces, no loose wall tops, wall props one-sided, no teleports`, () => {
      expect(oddCells(s)).toEqual([]);
      for (const p of (s.patches ?? []).filter((q) => q.ground && '-_+%='.includes(q.ground))) {   // the openings
        const offs = (s.objects ?? []).filter((o) => /lamp_seam_closed|false_wall_cracked/.test(String(o.parts?.[0]?.[0]))
          && p.cells.some(([x, y]) => (o.parts ?? []).some((r, j) => r.some((q, i) => q && o.x + i === x && o.y + j === y))));
        if (offs.length) expect(p.objects ?? [], `${p.id} draws in its opening`).toEqual([]);
      }
      const cov = covered(s);
      expect(wallFaults(rows(s.ground), cov)).toEqual([]);
      expect(wallFaults(withPatches(s), cov)).toEqual([]);
      expect(wallPropFaults(s, rows(s.ground))).toEqual([]);
      expect(wallPropFaults(s, withPatches(s))).toEqual([]);
      expect(teleports(s)).toEqual([]);
    });
  }

  it('RED: an odd ground-2 cell, a rubble tile, a 1-row face, a loose wall top and a bare teleport are all caught', () => {
    const s: Src = { ground: 'WWWWW\nWFFFW\nW-_-W\nW-%-W\nWWWWW\n', materials: { rubble: { from: 'rubble_tile' }, floor_stone: { from: 'stone' } },
      transitions: [{ x: 1, y: 2, targetMap: 'x' }] };
    expect(oddCells(s)).toEqual(['odd _ (2, 2)', 'rubble (2, 3) is its own tile, not the floor with a decal']);
    expect(wallFaults(rows(s.ground), new Set())).toEqual(['1-row face (1, 1)', '1-row face (2, 1)', '1-row face (3, 1)']);
    expect(wallFaults(rows('---\nWWW\n---\n'), new Set())).toEqual(['loose wall top (0, 1)', 'loose wall top (1, 1)', 'loose wall top (2, 1)']);
    expect(teleports(s)).toEqual(['x at (1, 2)']);
    expect(teleports({ ...s, inspect: [{ x: 1, y: 1 }] })).toEqual([]);
    const thin: Src = { ground: '---\nWFW\nWFW\n---\n', objects: [{ x: 1, y: 1, parts: [['n_0_0'], ['n_1_0']], on_wall: true }] };
    expect(wallPropFaults(thin, rows(thin.ground))).toEqual(['n (1, 1) reached from (1, 0)']);
  });
});
