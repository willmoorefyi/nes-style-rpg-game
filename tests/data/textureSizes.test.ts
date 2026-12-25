/**
 * Every image the game uploads as one texture must fit WebGL's MAX_TEXTURE_SIZE; a bigger PNG fails to upload and
 * every sprite on it draws as a black box. Apple GPUs allow 16384 px a side (2026-12-02: characters-ai.png had grown
 * to 2688 x 24576), but headless Chromium (SwiftShader, the factory's captures) and many integrated GPUs stop at 8192
 * (2026-12-25: characters-ai.png at 8736 x 8448 drew every field character black in captures; it is paged now).
 * Reads each PNG's IHDR (width, height at bytes 16-23).
 */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

const MAX_TEX_SIDE = 8192;
const FIELD_PAGE_PX = 4096;   // build_assets.py FIELD_PAGE_PX

function pngs(dir: string): string[] {
  return readdirSync(dir).flatMap((n) => {
    const p = join(dir, n);
    return statSync(p).isDirectory() ? pngs(p) : n.endsWith('.png') ? [p] : [];
  });
}

function size(path: string): [number, number] {
  const b = readFileSync(path).subarray(0, 24);
  return [b.readUInt32BE(16), b.readUInt32BE(20)];
}

describe('textures fit MAX_TEXTURE_SIZE', () => {
  const files = pngs('assets');
  it('finds the atlases', () => {
    expect(files).toEqual(expect.arrayContaining(['assets/sprites/characters-ai.png', 'assets/sprites/battle-characters-ai.png']));
  });
  it(`no PNG under assets/ is over ${MAX_TEX_SIDE} px a side`, () => {
    const over = files.map((f) => [f, ...size(f)] as const).filter(([, w, h]) => w > MAX_TEX_SIDE || h > MAX_TEX_SIDE);
    expect(over).toEqual([]);
  });
  it(`the 2x field atlas is paged: every page exists at its recorded size, at most ${FIELD_PAGE_PX} px a side, and every sheet is inside its page`, () => {
    const meta = JSON.parse(readFileSync('assets/sprites/characters-ai.json', 'utf8')) as { cell: [number, number]; cols: number;
      rows: number; fieldScale: number; pages: { file: string; w: number; h: number }[]; sheets: Record<string, { x: number; y: number; page?: number }> };
    expect(meta.pages[0].file).toBe('characters-ai.png');
    for (const p of meta.pages) {
      expect(size(join('assets/sprites', p.file)), p.file).toEqual([p.w, p.h]);
      expect(Math.max(p.w, p.h), p.file).toBeLessThanOrEqual(FIELD_PAGE_PX);
    }
    expect(files.filter((f) => /\/characters-ai(-\d+)?\.png$/.test(f)).length, 'no stale page file').toBe(meta.pages.length);
    const s = meta.fieldScale;
    for (const [id, o] of Object.entries(meta.sheets)) {
      const p = meta.pages[o.page ?? 0];
      expect(p, `${id}: page ${o.page}`).toBeDefined();
      expect((o.x + meta.cell[0] * meta.cols) * s, id).toBeLessThanOrEqual(p.w);
      expect((o.y + meta.cell[1] * meta.rows) * s, id).toBeLessThanOrEqual(p.h);
    }
  });
});
