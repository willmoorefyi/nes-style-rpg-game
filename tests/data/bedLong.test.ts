/**
 * PT3-B1 (docs/PLAYTEST_PT3_PLAN.md R6): the full-length bed built offline by assets-src/gen/bed_long.py from the
 * approved bed (furniture.png) and elf_prince's field sheet. Its byte-for-byte rebuild is
 * `python3 -I assets-src/gen/bed_long.py --check` (also run by assets-src/gen/selftest.py); this pins the format.
 */
import { describe, it, expect } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { readRgbaPng } from '../helpers/pngAlpha.js';

const DIR = 'assets-src/gen/approved';
const meta = JSON.parse(readFileSync(`${DIR}/interior/bed_long.json`, 'utf-8')) as {
  kit: string; backend: string; tool: string; tile: number; cells: string[][]; height: number; rows: number[];
  sources: Record<string, { file: string; sha256: string }>;
  bed_long: { blanket_band: number[]; blanket_rows: number[] };
};
const png = readRgbaPng(`${DIR}/interior/bed_long.png`);
const sha = (f: string) => createHash('sha256').update(readFileSync(`${DIR}/${f.replace(/^approved\//, '')}`)).digest('hex');
/** the opaque rows of one 48x96 column of the sheet, and its colours */
function column(c: number): { rows: number[]; colours: Set<string> } {
  const rows = new Set<number>();
  const colours = new Set<string>();
  for (let y = 0; y < 96; y++) for (let x = 0; x < 48; x++) {
    const i = (y * png.width + c * 48 + x) * 4;
    if (png.data[i + 3] > 0) { rows.add(y); colours.add(png.data.slice(i, i + 3).join(',')); }
  }
  return { rows: [...rows].sort((a, b) => a - b), colours };
}
function sourceColours(file: string): Set<string> {
  const p = readRgbaPng(`${DIR}/${file}`);
  const out = new Set<string>();
  for (let i = 0; i < p.data.length; i += 4) if (p.data[i + 3] > 0) out.add(p.data.slice(i, i + 3).join(','));
  return out;
}

describe('PT3-B1: the full-length bed', () => {
  it('is a 2x2 sheet of 48 px cells in the interior kit, built offline', () => {
    expect([png.width, png.height]).toEqual([96, 96]);
    expect(meta).toMatchObject({ kit: 'interior', backend: 'offline', tool: 'assets-src/gen/bed_long.py', tile: 48 });
    expect(meta.cells).toEqual([['bed_long_top', 'bed_long_prince_top'], ['bed_long_bottom', 'bed_long_prince_bottom']]);
  });

  it('records its sources by sha256, and they match the committed sheets', () => {
    expect(Object.keys(meta.sources).sort()).toEqual(['furniture', 'prince']);
    for (const s of Object.values(meta.sources)) expect(sha(s.file), s.file).toBe(s.sha256);
  });

  it('has binary alpha', () => {
    for (let i = 3; i < png.data.length; i += 4) expect([0, 255]).toContain(png.data[i]);
  });

  it('both beds draw about 88 px down to the second cell\'s last row, over both cells', () => {
    for (const c of [0, 1]) {
      const { rows } = column(c);
      expect(rows[0]).toBe(96 - meta.height);
      expect(rows[rows.length - 1]).toBe(95);
      expect(rows.length).toBe(meta.height);           // no gap: one solid bed
      expect(meta.height).toBeGreaterThanOrEqual(84);
      expect(rows[0]).toBeLessThan(48);                // the head on the top cell
    }
  });

  it('adds no colour: the plain bed only the furniture sheet\'s, the prince bed the furniture\'s and the prince\'s', () => {
    const furn = sourceColours('interior/furniture.png');
    const both = new Set([...furn, ...sourceColours('elf_prince/field.png')]);
    for (const col of column(0).colours) expect(furn.has(col), col).toBe(true);
    for (const col of column(1).colours) expect(both.has(col), col).toBe(true);
  });

  it('repeats only whole rows of the blanket band', () => {
    const [b0, b1] = meta.bed_long.blanket_band;
    expect(meta.bed_long.blanket_rows.every((r) => r >= b0 && r < b1)).toBe(true);
    expect(meta.bed_long.blanket_rows.length).toBeGreaterThan(b1 - b0);
  });
});
