/**
 * Playtest fix 2026-12-09 (the edge sweep): no Classic site prop (nor a converted classic dungeon's,
 * CS-L196) carries a baked square of floor or wall. The coal
 * heap and the pump wheel came in as squares of their render's ground, so the prop met the floor with a hard straight
 * cut. Every piece of the site sheets (`gen/approved/town/cs<n>_sites`) that stands or lies on the floor must have a
 * drawn silhouette: its opaque box may not be filled solid with three or more sides running flush along it. Floor
 * pieces (walked on), wall-face pieces (`kind: wall`, inset panels of a face by design) and the pieces below, square
 * by design, are exempt.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { siteProps } from '../helpers/siteRegistry.js';

const DIR = process.env.SITE_EDGES_DIR ?? 'assets-src/gen/approved/town';   // a scratch copy, to prove it fails
const POSES = siteProps<{ poses: Record<string, string> }>().poses;

/** Square on purpose, each with its reason. */
const SQUARE_BY_DESIGN: Record<string, string> = {
  cs1_false_wall_cracked: 'a wall cell (a secret door)',
  cs1_false_wall_open: 'a wall cell (a secret door)',
  cs2_false_wall_stone_pressed: 'a wall cell (a secret door)',
  cs2_king_door_closed: 'a door filling its doorway',
  cs2_king_door_open: 'a door filling its doorway',
  cs3_cavein_whole: 'a fall plugging a two-cell tunnel wall to wall',
  cs3_ossuary_pit: 'a stone-lined pit set into the floor',
  cs3_ruin_hatch_a: "a cell of Melmond's ruin with its hatch (cut from the ruin)",
  cs3_ruin_hatch_b: "a cell of Melmond's ruin with its hatch (cut from the ruin)",
  cs4_bulkhead_burst: 'a bulkhead filling its doorway',
  cs6_bulkhead_jammed: 'a bulkhead filling its doorway',
};

/** Every prop sheet of the site construction path (prefix, sheet): the sites' packs and the converted classic
 *  dungeons' (playtest fix 4, CS-L196: the Ice Cavern's `ice_props`). */
const SHEETS: Array<[string, string]> = [1, 2, 3, 4, 5, 6, 7].map((k): [string, string] => [`cs${k}`, `cs${k}_sites`])
  .concat([['ice', 'ice_props'], ['keep', 'keep_props'], ['marsh', 'marsh_props'], ['dwell', 'dwell_props']]);

interface Piece { at: [number, number]; cells: [number, number]; kind?: string | null }

function squareSides(img: ReturnType<typeof readRgbaPng>, x0: number, y0: number, w: number, h: number) {
  const a = (x: number, y: number) => img.data[((y0 + y) * img.width + x0 + x) * 4 + 3] > 0;
  let minX = w, minY = h, maxX = -1, maxY = -1, n = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (a(x, y)) {
    n++; minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y);
  }
  if (n < 40) return null;
  const bw = maxX - minX + 1, bh = maxY - minY + 1;
  const run = (xs: number[], ys: number[]) => xs.map((x, i) => (a(x, ys[i]) ? 1 : 0) as number).reduce((s, v) => s + v, 0);
  const row = (y: number) => run(Array.from({ length: bw }, (_, i) => minX + i), Array(bw).fill(y)) / bw;
  const col = (x: number) => run(Array(bh).fill(x), Array.from({ length: bh }, (_, i) => minY + i)) / bh;
  const sides = [row(minY), row(maxY), col(minX), col(maxX)].filter((v) => v >= 0.9).length;
  return { fill: n / (bw * bh), sides };
}

describe('site props have drawn edges, not baked squares', () => {
  for (const [pre, sheet] of SHEETS) {
    it(sheet, () => {
      const meta = JSON.parse(readFileSync(`${DIR}/${sheet}.json`, 'utf8')) as { tile: number; pieces: Record<string, Piece> };
      const img = readRgbaPng(`${DIR}/${sheet}.png`);
      const T = meta.tile;
      const bad: string[] = [];
      for (const [name, p] of Object.entries(meta.pieces)) {
        const id = `${pre}_${name}`;
        if (POSES[id] === 'floor' || p.kind === 'wall' || p.kind === 'floor' || SQUARE_BY_DESIGN[id]) continue;
        const s = squareSides(img, p.at[0] * T, p.at[1] * T, p.cells[0] * T, p.cells[1] * T);
        if (s && s.fill >= 0.95 && s.sides >= 3) bad.push(`${id} (fill ${s.fill.toFixed(2)}, ${s.sides} straight sides)`);
      }
      expect(bad).toEqual([]);
    });
  }

  it('every exemption names a piece that exists', () => {
    const all = new Set<string>();
    for (const [pre, sheet] of SHEETS) {
      const meta = JSON.parse(readFileSync(`${DIR}/${sheet}.json`, 'utf8')) as { pieces: Record<string, Piece> };
      for (const n of Object.keys(meta.pieces)) all.add(`${pre}_${n}`);
    }
    expect(Object.keys(SQUARE_BY_DESIGN).filter((id) => !all.has(id))).toEqual([]);
  });
});
