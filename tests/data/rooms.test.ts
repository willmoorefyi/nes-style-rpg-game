/**
 * PT3-R1 (docs/PLAYTEST_PT3_PLAN.md R1, "R1 table (D0)"): every built row of the room table is in its compiled map,
 * with the table's rects and doors, its chests inside, its roof and door art on disk, and (a locked row) a mystic_key
 * gate on every door cell. The table is read from the plan; `BUILT` names the rows built so far (R-D2 / R-D3 extend it).
 */
import { describe, it, expect } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'yaml';
import type { MapData } from '../../src/types/index.js';
import { roomAt } from '../../src/scenes/exploration/roomState.js';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const BUILT = ['L1', 'U1', 'U2', 'U3', 'U4',    // PT3-R1: the Temple of Fiends
  'L2', 'L3', 'L4', 'L5', 'L6', 'L7',              // PT3-R2: the other Mystic Key rooms
  ...Array.from({ length: 32 }, (_, i) => `U${i + 5}`).filter((id) => id !== 'U19')];   // PT3-R3: U5-U36 (U19 dropped, D-PT3R-31)

interface Row { id: string; map: string; rects: number[][]; doors: number[][]; locked: boolean; chests: string[] }

/** The rows of both R1 tables: `| L1 | map | room | rects | doors | locked | chests | ...` and `| U1 | map | room |
 *  rects | doors | chests | ...` (the unlocked table has no locked column). */
function tableRows(): Row[] {
  const plan = readFileSync(join(root, 'docs/PLAYTEST_PT3_PLAN.md'), 'utf-8');
  const section = plan.slice(plan.indexOf('### R1 table (D0)'), plan.indexOf('### R2.'));
  const nums = (s: string, re: RegExp) => [...s.matchAll(re)].map((m) => m[1].split(',').map(Number));
  return section.split('\n').filter((l) => /^\| [LU]\d+ \|/.test(l)).map((l) => {
    const c = l.split('|').map((s) => s.trim());
    const locked = c[1].startsWith('L');
    const chestCol = locked ? c[7] : c[6];
    return { id: c[1], map: c[2], rects: nums(c[4], /\[(\d+,\d+,\d+,\d+)\]/g), doors: nums(c[5], /\((\d+,\s*\d+)\)/g),
      locked, chests: [...chestCol.matchAll(/(chest_[a-z0-9_]+)/g)].map((m) => m[1]) };
  });
}

const compiled = (id: string): MapData => parse(readFileSync(join(root, `assets/maps/ai/${id}.yaml`), 'utf-8')) as MapData;

describe('the R1 room table', () => {
  const rows = tableRows();

  it('is in the plan: 42 rows, ids unique, every built id a row, U19 gone (D-PT3R-31)', () => {
    expect(rows.length).toBe(42);
    expect(rows.map((r) => r.id)).not.toContain('U19');
    expect(new Set(rows.map((r) => r.id)).size).toBe(rows.length);
    for (const id of BUILT) expect(rows.map((r) => r.id)).toContain(id);
  });

  for (const row of rows.filter((r) => BUILT.includes(r.id))) {
    describe(`${row.id}: ${row.map}`, () => {
      const map = compiled(row.map);
      const room = (map.rooms ?? []).find((r) => JSON.stringify(r.rects) === JSON.stringify(row.rects));

      it('has the table rects and doors', () => {
        expect(room, `no room with rects ${JSON.stringify(row.rects)}`).toBeDefined();
        expect(room!.doors.map((d) => [d.x, d.y])).toEqual(row.doors);
      });

      it('holds its chests', () => {
        for (const id of row.chests) {
          const npc = map.npcs.find((n) => n.id === id);
          expect(npc, id).toBeDefined();
          expect(roomAt([room!], npc!)?.id, id).toBe(room!.id);
        }
      });

      it('has its roof and door art on disk', () => {
        const roof = map.art?.roofs?.[room!.id];
        expect(roof).toBeDefined();
        expect(existsSync(join(root, roof!))).toBe(true);
        expect(room!.roof).toBeDefined();
        for (const d of room!.doors) {
          for (const part of [d.doorArt!.closed, d.doorArt!.open]) {
            expect(existsSync(join(root, map.art!.doors![part]))).toBe(true);
          }
        }
      });

      it(row.locked ? 'is locked: a mystic_key gate on every door cell' : 'is not locked', () => {
        for (const [x, y] of row.doors) {
          const gate = map.keyItemGates?.find((g) => g.x === x && g.y === y);
          if (row.locked) expect(gate?.requiredItem, `${x},${y}`).toBe('mystic_key');
          else expect(gate, `${x},${y}`).toBeUndefined();
        }
      });
    });
  }
});
