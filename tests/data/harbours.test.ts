/**
 * PT3 R4 (docs/PLAYTEST_PT3_PLAN.md item 7, Rev 2 R4, Rev 2.1): a real harbour at each of the six docks, on the
 * committed world source (`world.harbours`, written by `world.py` from `worldgen/harbour.py`'s records):
 * - a bay of at least 9 Water cells: its rectangle is Water but for its pier, closed (no Water, river or lake) on its
 *   three sides other than its mouth, and the mouth side opens on Water;
 * - a cobble quay (`:`) beside the bay, at least 3 cells;
 * - a plank pier (`=`) of 2-3 cells in one line inside the bay, its root on the quay;
 * - at least 2 berths (the Frost Shore `fir_ice` at least 1, Rev 2.1): the dock's canonical (x, y) and its `berths`,
 *   each a Water cell of the bay, every one but the canonical 4-adjacent to the quay or the pier;
 * - mooring posts (`dock_post`) at the harbour (Pravoka's are act 1's pins, `pravoka_mooring`).
 * The fishing boats are dressing where a 3x2 box fits (`world_harbours.content`); their count is reported only.
 */
import { describe, it, expect } from 'vitest';
import { loadWorldSource } from '../helpers/worldGrid.js';

interface HarbourRec {
  dock: string;
  rect: [number, number, number, number];
  mouth: 'N' | 'S' | 'E' | 'W';
  bay: [number, number][];
  quay: [number, number][];
  pier: [number, number][];
  berths: [number, number][];
}

const DOCKS = ['a1_pravoka', 'elf_port', 'ert_dwarf', 'ert_melmond', 'fir_crescent', 'fir_ice'];
const MIN_BERTHS: Record<string, number> = { fir_ice: 1 };
const WET = new Set(['o', 'r', '≈']);

const src = loadWorldSource();
const rows = src.ground.replace(/\n$/, '').split('\n');
const at = (x: number, y: number): string => rows[y]?.[x] ?? 'o';
const harbours = ((src.world as { harbours?: HarbourRec[] }).harbours ?? []);
const k = ([x, y]: [number, number]): string => `${x},${y}`;
const adj = (a: [number, number], b: [number, number]): boolean => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) === 1;

/** The cells just outside the rectangle on `side`. */
function outside([x0, y0, x1, y1]: HarbourRec['rect'], side: HarbourRec['mouth']): [number, number][] {
  const out: [number, number][] = [];
  if (side === 'N' || side === 'S') for (let x = x0; x <= x1; x++) out.push([x, side === 'N' ? y0 - 1 : y1 + 1]);
  else for (let y = y0; y <= y1; y++) out.push([side === 'W' ? x0 - 1 : x1 + 1, y]);
  return out;
}

describe('PT3 R4: a harbour at every dock', () => {
  it('the source lists one harbour per dock, the six docks', () => {
    expect(harbours.map((h) => h.dock).sort()).toEqual([...DOCKS].sort());
  });

  for (const id of DOCKS) {
    describe(id, () => {
      const h = harbours.find((r) => r.dock === id);
      const dock = (src.docks ?? []).find((d) => d.id === id);

      it('has its harbour record and its dock', () => {
        expect(h).toBeDefined();
        expect(dock).toBeDefined();
      });
      if (!h || !dock) return;
      const [x0, y0, x1, y1] = h.rect;
      const pier = new Set(h.pier.map(k));

      it('a bay of >= 9 Water cells, 3-5 wide and 4-6 deep, closed on 3 sides, open on its mouth', () => {
        const cells: [number, number][] = [];
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) cells.push([x, y]);
        for (const c of cells) expect(pier.has(k(c)) ? '=' : 'o', `bay ${k(c)}`).toBe(at(...c));
        expect(cells.filter((c) => at(...c) === 'o').length).toBeGreaterThanOrEqual(9);
        const [wide, deep] = h.mouth === 'N' || h.mouth === 'S' ? [x1 - x0 + 1, y1 - y0 + 1] : [y1 - y0 + 1, x1 - x0 + 1];
        expect(wide).toBeGreaterThanOrEqual(3);
        expect(wide).toBeLessThanOrEqual(5);
        expect(deep).toBeGreaterThanOrEqual(4);
        expect(deep).toBeLessThanOrEqual(6);
        for (const side of ['N', 'S', 'E', 'W'] as const) {
          const out = outside(h.rect, side);
          if (side === h.mouth) expect(out.some((c) => at(...c) === 'o'), 'the mouth opens on Water').toBe(true);
          else for (const c of out) expect(WET.has(at(...c)), `side ${side} ${k(c)} is closed`).toBe(false);
        }
      });

      it('a cobble quay round the head, >= 3 of its cells beside the bay, its corners joined to it', () => {
        for (const c of h.quay) {
          expect(at(...c), `quay ${k(c)}`).toBe(':');
          expect(h.bay.some((b) => adj(b, c)) || h.quay.some((q) => adj(q, c)), `quay ${k(c)} joined`).toBe(true);
        }
        expect(h.quay.filter((c) => h.bay.some((b) => adj(b, c))).length).toBeGreaterThanOrEqual(3);
      });

      it('a plank pier of 2-3 cells in a line inside the bay, its root on the quay', () => {
        expect(h.pier.length).toBeGreaterThanOrEqual(2);
        expect(h.pier.length).toBeLessThanOrEqual(3);
        const line = h.pier.every((c) => c[0] === h.pier[0][0]) || h.pier.every((c) => c[1] === h.pier[0][1]);
        expect(line).toBe(true);
        for (const c of h.pier) {
          expect(at(...c)).toBe('=');
          expect(c[0] >= x0 && c[0] <= x1 && c[1] >= y0 && c[1] <= y1).toBe(true);
        }
        expect(h.pier.some((c) => h.quay.some((q) => adj(c, q))), 'the pier starts at the quay').toBe(true);
      });

      it(`>= ${MIN_BERTHS[id] ?? 2} berths: the canonical one and the bay's cells along the quay and the pier`, () => {
        const all: [number, number][] = [[dock.x, dock.y], ...(dock.berths ?? [])];
        expect(all.length).toBeGreaterThanOrEqual(MIN_BERTHS[id] ?? 2);
        expect(all.map(k).sort()).toEqual(h.berths.map(k).sort());
        const walk = [...h.quay, ...h.pier];
        for (const c of all) {
          expect(at(...c), `berth ${k(c)}`).toBe('o');
          expect(c[0] >= x0 && c[0] <= x1 && c[1] >= y0 && c[1] <= y1, `berth ${k(c)} in the bay`).toBe(true);
        }
        for (const c of dock.berths ?? []) expect(walk.some((q) => adj(c, q)), `berth ${k(c)}`).toBe(true);
      });

      it('mooring posts at the harbour', () => {
        const posts = (src as unknown as { objects: { x: number; y: number; parts?: string[][] }[] }).objects
          .filter((o) => JSON.stringify(o.parts ?? []).includes('dock_post')
            && o.x >= x0 - 2 && o.x <= x1 + 2 && o.y >= y0 - 2 && o.y <= y1 + 2);
        expect(posts.length).toBeGreaterThanOrEqual(2);
      });
    });
  }
});
