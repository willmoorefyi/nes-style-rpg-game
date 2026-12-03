/**
 * QOL walk-behind (2026-12-03, assets-src/tools/walk_behind.py): the upper rows of a tall prop (a pillar's capital,
 * a statue's head, a fountain's spout, a lamp head, a well's roof, a town set piece's crown) are drawn over
 * characters and walkable, like a house's ridge row; the base blocks. A top cell set against a wall, on an NPC /
 * inspect / transition cell, in a sealed pocket or one that would open a way through stays blocked and drawn under
 * characters. The checks read the map sources for the placements and the compiled maps (collision, above chunks).
 */
import { describe, it, expect } from 'vitest';
import { readdirSync, readFileSync } from 'node:fs';
import { join, basename } from 'node:path';
import { parse } from 'yaml';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { WalkingMode } from '../../src/entities/WalkingMode.js';
import type { MapData } from '../../src/types/index.js';
import { readPngAlpha } from '../helpers/pngAlpha.js';

interface Obj { type: string; parts?: Array<Array<string | null>>; x: number; y: number; behind_rows?: number;
  [k: string]: unknown }
interface Source { id: string; objects?: Obj[] }

const SRC = 'assets-src/maps';
const OUT = 'assets/maps/ai';
/** the surveyed kinds and their walk-behind rows (walk_behind.FAMILY_ROWS) */
const ROWS: Record<string, number> = {
  pillar: 1, statue: 1, tpillar: 1, tpillar_broken: 1, fiend_statue: 1, fountain: 1,
  drg_pillar: 1, drg_statue: 1, drg_statue_big: 1, drg_perch: 1, dwf_pillar: 1, dwf_king: 1,
  cor_well: 1, cor_haycart: 1, cor_hall: 1, elf_lamp: 1, elf_moongate: 1, elf_tree: 2,
  cre_wellhead: 1, luf_pylon: 1, luf_legionary: 1, luf_forum: 2, onr_lantern: 1, onr_netrack: 1,
  gai_shrine: 1, gai_kite: 2, stall: 1, tower: 1, windmill_icon: 1, dome_icon: 1,
  bell_tower_icon: 1, lighthouse_icon: 2, tent_icon: 1,
};
const OWN_LAYERS = ['above', 'above_rows', 'walkable_rows', 'on_wall', 'on_water', 'passage', 'waterline', 'offset'];
/** top rows the cut leaves empty (nothing drawn there, so nothing to stand behind): walkable, drawn above nothing */
const EMPTY_TOP: Record<string, number[]> = { elf_tree: [0] };
const FOUNTAIN = [['fountain_00', 'fountain_01'], ['fountain_10', 'fountain_11']];

function familyOf(o: Obj): string | null {
  if (o.type === 'fountain') return 'fountain';
  if (o.type !== 'deco' || !o.parts) return null;
  const fams = new Set(o.parts.flat().filter((n): n is string => !!n)
    .map((n) => /^(.+)_\d+_\d+$/.exec(n)?.[1] ?? n.replace(/_(top|bottom)$/, '')));
  return fams.size === 1 ? [...fams][0] : null;
}

interface Placement { map: string; fam: string; o: Obj; rows: number; parts: Array<Array<string | null>> }
const placements: Placement[] = readdirSync(SRC)
  .filter((f) => f.endsWith('.yaml') && f !== 'overworld.yaml')
  .flatMap((f) => {
    const s = parse(readFileSync(join(SRC, f), 'utf-8')) as Source;
    return (s.objects ?? []).flatMap((o) => {
      const fam = familyOf(o);
      if (!fam || !(fam in ROWS) || OWN_LAYERS.some((k) => o[k])) return [];
      const rows = o.behind_rows ?? ROWS[fam];
      return rows ? [{ map: s.id, fam, o, rows, parts: o.type === 'fountain' ? FOUNTAIN : o.parts! }] : [];
    });
  });

const walk = new WalkingMode();
const compiled = new Map<string, { m: MapData; col: CollisionMap; above: (x: number, y: number) => boolean }>();
function mapOf(id: string) {
  let c = compiled.get(id);
  if (!c) {
    const m = parse(readFileSync(join(OUT, `${id}.yaml`), 'utf-8')) as MapData & {
      art: { tile: number; chunk: number; above: Array<string | null> } };
    const { tile, chunk } = m.art;
    const alphas = new Map<string, { width: number; alpha: Uint8Array }>();
    for (const rel of m.art.above) {
      if (!rel) continue;
      const [, r, cc] = /above_(\d+)_(\d+)\.png$/.exec(basename(rel))!;
      alphas.set(`${r},${cc}`, readPngAlpha(rel));
    }
    /** the cell has any above-layer (drawn over characters) pixel */
    const above = (x: number, y: number): boolean => {
      const img = alphas.get(`${Math.floor(y / chunk)},${Math.floor(x / chunk)}`);
      if (!img) return false;
      const x0 = (x % chunk) * tile, y0 = (y % chunk) * tile;
      for (let py = y0; py < y0 + tile; py++) {
        for (let px = x0; px < x0 + tile; px++) if (img.alpha[py * img.width + px] > 0) return true;
      }
      return false;
    };
    c = { m, col: new CollisionMap(m), above };
    compiled.set(id, c);
  }
  return c;
}

describe('QOL walk-behind: tall props', () => {
  it('finds the surveyed placements', () => {
    expect(placements.length).toBeGreaterThanOrEqual(250);
  });

  it('a top cell is walkable exactly when it is drawn over characters, and the cell below its art blocks', () => {
    const bad: string[] = [];
    for (const { map, fam, o, rows, parts } of placements) {
      const { col, above } = mapOf(map);
      for (let j = 0; j < rows; j++) {
        parts[j].forEach((_, i) => {
          const x = o.x + i, y = o.y + j, at = `${map} ${fam} (${o.x}, ${o.y}) cell (${x}, ${y})`;
          const open = col.isWalkable(x, y, walk), over = above(x, y);
          if (open !== over && !(open && EMPTY_TOP[fam]?.includes(j))) bad.push(`${at}: walkable ${open}, drawn above ${over}`);
          if (open && j === rows - 1 && col.isWalkable(x, y + 1, walk)) bad.push(`${at}: the base cell below is walkable`);
        });
      }
      // the base rows are never drawn over characters
      for (let j = rows; j < parts.length; j++) {
        parts[j].forEach((n, i) => {
          if (n && above(o.x + i, o.y + j)) bad.push(`${map} ${fam} (${o.x}, ${o.y}) base cell (${o.x + i}, ${o.y + j}) drawn above`);
        });
      }
    }
    expect(bad).toEqual([]);
  });

  it('the columns, statues and fountains open their upper cells (but where set against a wall or sealed)', () => {
    const opened = (fam: string) => placements.filter((p) => p.fam === fam
      && p.parts[0].some((_, i) => mapOf(p.map).col.isWalkable(p.o.x + i, p.o.y, walk))).length;
    expect(opened('pillar')).toBeGreaterThanOrEqual(74);    // 76 placements by default; the dais's 2 are sealed
    expect(opened('statue')).toBeGreaterThanOrEqual(30);
    expect(opened('tpillar')).toBeGreaterThanOrEqual(40);
    expect(opened('fountain')).toBe(placements.filter((p) => p.fam === 'fountain').length);
  });

  it("Cornelia's market fountains: the spout row walks behind, the basin blocks", () => {
    const { col, above } = mapOf('cornelia');
    for (const x0 of [24, 35]) {
      for (const x of [x0, x0 + 1]) {
        expect(col.isWalkable(x, 42, walk), `(${x}, 42)`).toBe(true);
        expect(above(x, 42), `(${x}, 42) above`).toBe(true);
        expect(col.isWalkable(x, 43, walk), `(${x}, 43)`).toBe(false);
      }
    }
  });

  it("the throne room's dais pillars stay solid (they seal the dais behind the royals)", () => {
    const { col } = mapOf('cornelia-castle-2f');
    for (const x of [19, 24]) expect(col.isWalkable(x, 6, walk), `(${x}, 6)`).toBe(false);
  });
});
