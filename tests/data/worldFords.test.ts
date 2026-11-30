/**
 * PT3 R2 (docs/PLAYTEST_PT3_PLAN.md item 2): no stray ford on the world map. On the committed world source every `=`
 * cell has water (Water, river or lake) on both flanks of its crossing: north and south of it for an east-west
 * crossing, or east and west for a north-south one, a flank looking past the bridge's own `=` cells (the north bridge
 * is two cells wide). Exempt: the cells the composer lists in `world.fordExempt` (the pinned act-1 bridge patch, the
 * jetty, the footbridges, Pravoka's quay and the harbour piers), which `world.py`'s `fords` line exempts too
 * (`worldgen/gates_fords.py`). The bridge to nowhere at (164, 133), a ford over a river's dry tail, is gone.
 */
import { describe, it, expect } from 'vitest';
import { WorldGrid, loadWorldSource } from '../helpers/worldGrid.js';

const WATER = new Set(['o', 'r', '≈']);

/** The first cell past the `=` run from (x, y) in direction (dx, dy). */
function flank(g: WorldGrid, x: number, y: number, dx: number, dy: number): string {
  let cx = x + dx;
  let cy = y + dy;
  while (g.at(cx, cy) === '=' && cx >= 0 && cy >= 0 && cx < g.w && cy < g.h) { cx += dx; cy += dy; }
  return g.at(cx, cy);
}

/** The `=` cells outside `exempt` with no water on both flanks of either axis, as "x,y". */
export function dryFords(g: WorldGrid, exempt: Set<string> = new Set()): string[] {
  const out: string[] = [];
  for (let y = 0; y < g.h; y++) {
    for (let x = 0; x < g.w; x++) {
      if (g.at(x, y) !== '=' || exempt.has(`${x},${y}`)) continue;
      const ns = WATER.has(flank(g, x, y, 0, -1)) && WATER.has(flank(g, x, y, 0, 1));
      const ew = WATER.has(flank(g, x, y, -1, 0)) && WATER.has(flank(g, x, y, 1, 0));
      if (!ns && !ew) out.push(`${x},${y}`);
    }
  }
  return out;
}

const grid = (rows: string[]): WorldGrid => new WorldGrid(rows.map((r) => [...r]));

describe('PT3 R2: every ford has water on both flanks of its crossing', () => {
  const src = loadWorldSource();
  const g = WorldGrid.of(src, { bridge: true });
  const exempt = new Set((src.world.fordExempt ?? []).map(([x, y]) => `${x},${y}`));

  it('the composer lists the exempt cells, the north bridge patch among them', () => {
    const patch = src.patches.find((p) => p.id === 'north_bridge');
    expect(patch).toBeDefined();
    for (const [x, y] of patch!.cells) expect(exempt.has(`${x},${y}`)).toBe(true);
  });

  it('every `=` cell outside the exempt ones is wet on both flanks of its crossing', () => {
    expect(dryFords(g, exempt)).toEqual([]);
  });

  it('the stray ford at (164, 133) is gone: no dry-flanked ford there', () => {
    // PT3 R3: the massif pass moved the generated rivers, and a river now runs east-west under (164, 133), so a
    // corridor's ford may stand there again; it is wet on both flanks (the old one was over a dry tail)
    if (g.at(164, 133) === '=') expect(['r', '≈']).toContain(g.at(163, 133));
    expect(dryFords(g, exempt)).not.toContain('164,133');
  });

  it('the rule fails on a dry-flanked ford and passes a river crossing and a two-wide bridge (mutated grids)', () => {
    expect(dryFords(grid(['...', 'r=.', '...']))).toEqual(['1,1']);
    expect(dryFords(grid(['.r.', '.=.', '.r.']))).toEqual([]);
    expect(dryFords(grid(['....', 'o==o', 'o==o', 'o==o', '....']))).toEqual([]);
    expect(dryFords(grid(['....', '.==.', 'o==o', '.==.', '....']))).toEqual(['1,1', '2,1', '1,3', '2,3']);
  });
});
