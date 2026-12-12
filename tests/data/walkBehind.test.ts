/**
 * QOL walk-behind (2026-12-03, assets-src/tools/walk_behind.py; the default since pass TDR, user ruling 2026-12-04):
 * every standing object two or more rows tall on a non-world map (a pillar's capital, a statue's head, a fountain's
 * spout, a lamp head, a well's roof, a stall's awning, a town prop's top) has its upper rows (all but its base row)
 * drawn over characters and walkable, like a house's ridge row; the base blocks. The exceptions are walk_behind.py's
 * EXCEPT (flat or not standing, each with a reason) and ROWS (a building's facade: fewer rows), `behind_rows: 0`
 * opts out. A top cell set against a wall, on an NPC / inspect / transition cell, in a sealed pocket or one that
 * would open a way through stays blocked and drawn under characters. The checks read the map sources for the
 * placements and the compiled maps (collision, above chunks).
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
  block?: boolean; [k: string]: unknown }
interface Source { id: string; objects?: Obj[]; regions?: unknown; world?: unknown; terrain?: string }

const SRC = 'assets-src/maps';
const OUT = 'assets/maps/ai';
const WB_PY = readFileSync('assets-src/tools/walk_behind.py', 'utf-8');
/** the keys of a top-level python dict literal of walk_behind.py */
function pyDict(name: string): Map<string, string> {
  const m = new RegExp(`^${name} = \\{\\n([\\s\\S]*?)^\\}`, 'm').exec(WB_PY);
  if (!m) throw new Error(`walk_behind.py: no ${name}`);
  return new Map([...m[1].matchAll(/^\s+"([a-z0-9_]+)":\s*([^,#\n]+)/gm)].map((g) => [g[1], g[2].trim()]));
}
/** the families that are not standing (no default), with their reasons */
const EXCEPT = pyDict('EXCEPT');
/** the buildings walking behind fewer rows than h - 1 */
const ROWS = new Map([...pyDict('ROWS')].map(([k, v]) => [k, Number(v)]));
const OWN_LAYERS = ['above', 'above_rows', 'walkable_rows', 'on_wall', 'on_water', 'passage', 'waterline', 'offset'];
/** top rows the cut leaves empty (nothing drawn there, so nothing to stand behind): walkable, drawn above nothing */
const EMPTY_TOP: Record<string, number[]> = { elf_tree: [0], pra_stall: [0], gai_flagpole: [0, 1] };
/** single top cells (row,col) the cut leaves empty: the aqueduct's right pier ends below its top row */
const EMPTY_CELL: Record<string, string[]> = { luf_aqueduct: ['0,2'] };
const FOUNTAIN = [['fountain_00', 'fountain_01'], ['fountain_10', 'fountain_11']];

function familyOf(o: Obj): string | null {
  if (o.type === 'fountain') return 'fountain';
  if (o.type !== 'deco' || !o.parts) return null;
  const fams = new Set(o.parts.flat().filter((n): n is string => !!n)
    .map((n) => /^(.+)_\d+_\d+$/.exec(n)?.[1] ?? n.replace(/_(top|bottom)$/, '')));
  return fams.size === 1 ? [...fams][0] : null;
}

interface Placement { map: string; fam: string; o: Obj; rows: number; parts: Array<Array<string | null>> }
/** every standing object of 2+ rows on a non-world map, with the walk-behind rows the default gives it */
const tall: Placement[] = readdirSync(SRC)
  .filter((f) => f.endsWith('.yaml'))
  .flatMap((f) => {
    const s = parse(readFileSync(join(SRC, f), 'utf-8')) as Source;
    if (s.regions || s.world || s.terrain === 'organic') return [];
    return (s.objects ?? []).flatMap((o) => {
      const fam = familyOf(o);
      if (o.type === 'fountain') return [{ map: s.id, fam: 'fountain', o, rows: o.behind_rows ?? 1, parts: FOUNTAIN }];
      if (o.type !== 'deco' || !o.parts || o.parts.length < 2 || o.block === false) return [];
      if (OWN_LAYERS.some((k) => o[k])) return [];
      if (fam && EXCEPT.has(fam) && o.behind_rows === undefined) return [];
      const rows = o.behind_rows ?? (fam && ROWS.has(fam) ? ROWS.get(fam)! : o.parts.length - 1);
      return [{ map: s.id, fam: fam ?? 'mixed', o, rows, parts: o.parts }];
    });
  });
const placements = tall.filter((p) => p.rows > 0);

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
    expect(placements.length).toBeGreaterThanOrEqual(300);
  });

  it('every standing object of 2+ rows without an opt-out walks behind all but its base row', () => {
    // (failing first: before TDR only the families of a listed table did; the TD props blocked on every row)
    const solid = tall.filter((p) => p.rows === 0 && p.o.behind_rows !== 0).map((p) => `${p.map} ${p.fam}`);
    expect(solid).toEqual([]);
    const notAll = tall.filter((p) => p.rows > 0 && p.rows < p.parts.length - 1 && !ROWS.has(p.fam)
      && p.o.behind_rows === undefined).map((p) => `${p.map} ${p.fam}`);
    expect(notAll).toEqual([]);
    // the default reaches the compiled maps: some upper cell of every such object is walkable unless the safety
    // checks kept all of them solid (counted below), and the pass-TD props open theirs
    const td = placements.filter((p) => p.fam.startsWith('td_'));
    expect(td.length).toBeGreaterThanOrEqual(20);
    const shut = td.filter((p) => !p.parts.slice(0, p.rows).some((row, j) => row.some((_, i) =>
      mapOf(p.map).col.isWalkable(p.o.x + i, p.o.y + j, walk)))).map((p) => `${p.map} ${p.fam} (${p.o.x}, ${p.o.y})`);
    expect(shut.length, shut.join('; ')).toBeLessThanOrEqual(Math.floor(td.length / 4));
  });

  it('every exception names its reason', () => {
    expect(EXCEPT.size).toBeGreaterThan(0);
    for (const [fam, why] of EXCEPT) expect(why.length, fam).toBeGreaterThan(10);
  });

  it('a top cell is walkable exactly when it is drawn over characters, and the cell below its art blocks', () => {
    const bad: string[] = [];
    for (const { map, fam, o, rows, parts } of placements) {
      const { col, above } = mapOf(map);
      for (let j = 0; j < rows; j++) {
        parts[j].forEach((n, i) => {
          if (!n && o.collide !== 'alpha') return;     // an empty part on open ground: not the prop's cell
          const x = o.x + i, y = o.y + j, at = `${map} ${fam} (${o.x}, ${o.y}) cell (${x}, ${y})`;
          const open = col.isWalkable(x, y, walk), over = above(x, y);
          const empty = !!(EMPTY_TOP[fam]?.includes(j) || EMPTY_CELL[fam]?.includes(`${j},${i}`));
          if (open !== over && !(open && empty)) bad.push(`${at}: walkable ${open}, drawn above ${over}`);
          if (open && !empty && j === rows - 1 && col.isWalkable(x, y + 1, walk)) bad.push(`${at}: the base cell below is walkable`);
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
    expect(opened('pillar')).toBeGreaterThanOrEqual(40);    // int-classic (CS-L321): 40 measured on the five merged classic tranches (A-E each turned kit pillars into their packs' own columns: B 14, C 10, D 14, E); the dais's 2 are sealed
    expect(opened('statue')).toBeGreaterThanOrEqual(17);   // int-classic (CS-L321): 17 measured (B's 4, C's 8, D's 3 and E's kit statues became their packs' own)
    expect(opened('tpillar')).toBeGreaterThanOrEqual(60);   // int-classic (CS-L321): 60 measured (the converted keep, temples and shrine place more broken temple columns than before; the Ice Cavern's 16 became its own ice columns)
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
