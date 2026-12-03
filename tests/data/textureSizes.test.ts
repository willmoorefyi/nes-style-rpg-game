/**
 * Every image the game uploads as one texture must fit WebGL's MAX_TEXTURE_SIZE. Apple GPUs (and the common desktop
 * floor) allow 16384 px a side; a bigger PNG fails to upload and every sprite on it draws as a black box (2026-12-02:
 * characters-ai.png had grown to 2688 x 24576). Reads each PNG's IHDR (width, height at bytes 16-23).
 */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

const MAX_TEX_SIDE = 16384;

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
});
