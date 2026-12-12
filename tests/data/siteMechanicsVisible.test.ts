/**
 * CS-1 fix (docs/CLASSIC_SITES_PLAN.md, implementation log CS-L25): every lever, loose stone and plate on a site map
 * is drawn, and each mechanic has a hint near it. A lever (an inspect cell with `setFlag`, `clearFlag` or
 * `toggleFlag`) stands on or beside a placed object's cell; a plate (a sequence cell) is a drawn cell, a distinct
 * ground (`+`) or an object; and within 6 cells of each lever or plate an inspect cell without a flag effect (or the
 * lever's own text) says what it is. CS-1L (L5): a drop (a transition into a site map on a cell with no stair drawn:
 * a pit, a burrow) is a mechanic too, and needs its hint.
 */
import { describe, expect, it } from 'vitest';
import { BUILT_MAP_IDS, sourceRaw } from '../helpers/sitesRepo.js';

type Obj = { x: number; y: number; parts?: (string | null)[][] };
type Cell = { x: number; y: number; setFlag?: string; clearFlag?: string; toggleFlag?: string };

describe('site mechanics are visible and hinted', () => {
  for (const id of [...BUILT_MAP_IDS].sort()) {
    it(id, () => {
      const src = sourceRaw(id);
      const rows = (src.ground as string).replace(/\n$/, '').split('\n');
      const objCells = new Set(((src.objects as Obj[]) ?? []).flatMap((o) => (o.parts ?? [[null]])
        .flatMap((r, j) => r.map((p, i) => (p ? `${o.x + i},${o.y + j}` : '')))).filter(Boolean));
      const insp = (src.inspect as Cell[] | undefined) ?? [];
      const levers = insp.filter((c) => c.setFlag || c.clearFlag || c.toggleFlag);
      const near = (a: { x: number; y: number }, b: { x: number; y: number }, d: number): boolean =>
        Math.abs(a.x - b.x) + Math.abs(a.y - b.y) <= d;
      for (const l of levers) {
        const drawn = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => objCells.has(`${l.x + dx},${l.y + dy}`));
        expect(drawn, `lever at (${l.x}, ${l.y}) is drawn`).toBe(true);
      }
      const plates = ((src.sequences as { cells: [number, number][] }[] | undefined) ?? []).flatMap((s) => s.cells);
      for (const [x, y] of plates) expect(rows[y][x] === '+' || objCells.has(`${x},${y}`), `plate at (${x}, ${y}) is drawn`).toBe(true);
      const stairs = new Set(((src.objects as Obj[]) ?? []).filter((o) => /(^|_)(stairs?|stairwell)(_|$)/.test(String(o.parts?.[0]?.[0] ?? '')))   // T0: a pack's `<pack>_stair_*` too
        .flatMap((o) => (o.parts ?? []).flatMap((r, j) => r.map((p, i) => (p ? `${o.x + i},${o.y + j}` : '')))));
      const drops = ((src.transitions as { x: number; y: number; targetMap: string }[] | undefined) ?? [])
        .filter((t) => BUILT_MAP_IDS.has(t.targetMap) && !stairs.has(`${t.x},${t.y}`));
      for (const d of drops) expect(rows[d.y][d.x] === '+' || objCells.has(`${d.x},${d.y}`), `drop at (${d.x}, ${d.y}) is drawn`).toBe(true);
      const mechanics = [...levers, ...plates.map(([x, y]) => ({ x, y })), ...drops];
      const hints = insp.filter((c) => !(c.setFlag || c.clearFlag || c.toggleFlag));
      for (const m of mechanics) expect(hints.some((h) => near(h, m, 6)), `a hint near (${m.x}, ${m.y})`).toBe(true);
    });
  }
});
