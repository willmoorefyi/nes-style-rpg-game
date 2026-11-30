/**
 * PT3 R3 (docs/PLAYTEST_PT3_PLAN.md item 3): act 1's mountain ranges are natural massifs, not the straight 2-cell
 * rectangles of pass S1 (the north shore ridge, the vale wall, Matoya's box, the spur, the temple hollow's wall). On
 * the committed world source, over act 1's mainland (the box round pass S1's walls, Cornelia-relative x -27..71,
 * y -53..-6, world x 119..217, y 102..149): no straight boundary between Mountain `m` and any other cell runs along
 * one row or column for more than 8 cells, and no range keeps one width for more than 10 cells (a chain of equal,
 * overlapping runs in consecutive rows or columns). `world.py`'s gated `ranges` line checks the same rules over every
 * range of the world (`worldgen/gates_ranges.py`).
 */
import { describe, it, expect } from 'vitest';
import { WorldGrid, loadWorldSource } from '../helpers/worldGrid.js';

const EDGE_MAX = 8;
const WIDTH_MAX = 10;
const BOX = { x0: 119, y0: 102, x1: 217, y1: 149 };

type Box = typeof BOX;
const isM = (g: WorldGrid, x: number, y: number): boolean => g.at(x, y) === 'm';

/** Runs of true in a boolean line: [start, length]. */
function runs(line: boolean[]): [number, number][] {
  const out: [number, number][] = [];
  let s = -1;
  line.forEach((v, i) => {
    if (v && s < 0) s = i;
    if (!v && s >= 0) { out.push([s, i - s]); s = -1; }
  });
  if (s >= 0) out.push([s, line.length - s]);
  return out;
}

/** The straight m / non-m edges over EDGE_MAX cells inside the box, as "side x,y xlen". */
export function straightEdges(g: WorldGrid, b: Box): string[] {
  const out: string[] = [];
  const sides: [string, number, number][] = [['N', 0, -1], ['S', 0, 1], ['W', -1, 0], ['E', 1, 0]];
  for (const [side, dx, dy] of sides) {
    const alongX = dy !== 0;
    const lines = alongX ? b.y1 - b.y0 + 1 : b.x1 - b.x0 + 1;
    for (let i = 0; i < lines; i++) {
      const line: boolean[] = [];
      const n = alongX ? b.x1 - b.x0 + 1 : b.y1 - b.y0 + 1;
      for (let j = 0; j < n; j++) {
        const x = alongX ? b.x0 + j : b.x0 + i;
        const y = alongX ? b.y0 + i : b.y0 + j;
        line.push(isM(g, x, y) && !isM(g, x + dx, y + dy));
      }
      for (const [s, len] of runs(line)) {
        if (len > EDGE_MAX) out.push(`${side} ${alongX ? b.x0 + s : b.x0 + i},${alongX ? b.y0 + i : b.y0 + s} x${len}`);
      }
    }
  }
  return out;
}

/** The stretches of one range width over WIDTH_MAX cells inside the box (both axes), as "axis x,y wW xLEN". */
export function uniformWidths(g: WorldGrid, b: Box): string[] {
  const out: string[] = [];
  for (const axis of ['ns', 'ew'] as const) {
    const rows = axis === 'ns' ? b.y1 - b.y0 + 1 : b.x1 - b.x0 + 1;
    const cols = axis === 'ns' ? b.x1 - b.x0 + 1 : b.y1 - b.y0 + 1;
    let live: { s: number; n: number; first: number; len: number }[] = [];
    for (let r = 0; r <= rows; r++) {
      const line: boolean[] = [];
      for (let c = 0; c < cols && r < rows; c++) {
        line.push(axis === 'ns' ? isM(g, b.x0 + c, b.y0 + r) : isM(g, b.x0 + r, b.y0 + c));
      }
      const next = runs(line).map(([s, n]) => {
        const prev = live.find((p) => p.n === n && p.s < s + n && s < p.s + p.n);
        return prev ? { s, n, first: prev.first, len: prev.len + 1 } : { s, n, first: r, len: 1 };
      });
      for (const p of live) {
        const goesOn = next.some((q) => q.first === p.first && q.len === p.len + 1 && q.n === p.n);
        if (p.len > WIDTH_MAX && !goesOn) out.push(`${axis} row ${p.first} w${p.n} x${p.len}`);
      }
      live = next;
    }
  }
  return out;
}

const grid = (rows: string[]): WorldGrid => new WorldGrid(rows.map((r) => [...r]));

describe('PT3 R3: act 1 ranges are natural massifs', () => {
  const g = WorldGrid.of(loadWorldSource(), { bridge: true });

  it('no straight mountain edge over 8 cells on act 1 mainland', () => {
    expect(straightEdges(g, BOX)).toEqual([]);
  });

  it('no act-1 range of one width over 10 cells', () => {
    expect(uniformWidths(g, BOX)).toEqual([]);
  });

  it('the rules fail a straight 2x20 rectangle and pass a ragged range (mutated grids)', () => {
    const rect = ['......................', '.' + 'm'.repeat(20) + '.', '.' + 'm'.repeat(20) + '.',
      '......................'];
    const b = { x0: 0, y0: 0, x1: 21, y1: 3 };
    expect(straightEdges(grid(rect), b).length).toBeGreaterThan(0);
    expect(uniformWidths(grid(rect), b).length).toBeGreaterThan(0);
    const ragged = ['..m....m...', '.mmm..mmm..', 'mmmmmmmmm..', '..mmmm.mm.m', '...m....mm.'];
    const r = { x0: 0, y0: 0, x1: 10, y1: 4 };
    expect(straightEdges(grid(ragged), r)).toEqual([]);
    expect(uniformWidths(grid(ragged), r)).toEqual([]);
  });
});
