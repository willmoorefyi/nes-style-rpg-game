/**
 * RA-I-229 (the hand and gun audit, 2026-12-24; docs/agents/heroes.md, "Named fists"; importer:
 * assets-src/gen/hero_hw_over.py, data assets-src/gen/hero_hw_over.yaml): a fist the over band used to miss on a gun
 * pose (the second hand of a two-hand hold; the recorded fist of a class whose base rod is behind the figure) is in
 * the built atlas: the frame's over cell holds body px at every named point, and every front row of the frame draws it.
 */
import { describe, expect, it } from 'vitest';
import { execFile } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { promisify } from 'node:util';
import { parse } from 'yaml';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { readRgbaPng, type RgbaImage } from '../helpers/pngAlpha.js';

interface Row { x: number; y: number; z: 'front' | 'back'; over?: boolean }
interface Sheet {
  page: number; row: number; cols: number; poses: string[];
  grips: Record<string, { x: number; y: number; z: 'front' | 'back' }>;
  bladeHold?: { overRow?: number; groups: { name: string; frames: Record<string, Row> }[] };
}
interface Named { fist?: boolean; also?: [number, number][]; r?: number }
const meta = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const named = parse(readFileSync('assets-src/gen/hero_hw_over.yaml', 'utf8')) as Record<string, Record<string, Named>>;
const CELL = 80;
const R = 4;
const sheet = (cls: string): Sheet => meta.sheets[`${cls}@hw`] as unknown as Sheet;

const pages = new Map<number, RgbaImage>();
function page(i: number): RgbaImage {
  let p = pages.get(i);
  if (!p) {
    p = readRgbaPng(`assets/sprites/${(meta.pages ?? [])[i].file}`);
    pages.set(i, p);
  }
  return p;
}
/** The RGBA of native px (x, y) of frame `i`'s cell in the band starting at band row `row`. */
function px(s: Sheet, row: number, i: number, x: number, y: number): number[] {
  const img = page(s.page);
  const at = (((row + Math.floor(i / s.cols)) * CELL + y) * img.width + (i % s.cols) * CELL + x) * 4;
  return [img.data[at], img.data[at + 1], img.data[at + 2], img.data[at + 3]];
}
/** Opaque px of the frame's over cell within `r` px of (cx, cy); every over px must be the body's own px. */
function overNear(s: Sheet, i: number, cx: number, cy: number, r: number): number {
  let n = 0;
  for (let y = Math.max(0, Math.floor(cy - r)); y <= Math.min(CELL - 1, Math.ceil(cy + r)); y++) {
    for (let x = Math.max(0, Math.floor(cx - r)); x <= Math.min(CELL - 1, Math.ceil(cx + r)); x++) {
      const o = px(s, s.bladeHold!.overRow!, i, x, y);
      if (o[3] === 0) continue;
      expect(o, `over px ${x},${y}`).toEqual(px(s, s.row, i, x, y));
      n++;
    }
  }
  return n;
}

describe('RA-I-229: the named fists of the over band', () => {
  it('hero_hw_over selftest passes', async () => {
    let out = '';
    try {
      out = (await promisify(execFile)('python3', ['-I', 'assets-src/gen/hero_hw_over.py'], { encoding: 'utf-8' })).stdout;
    } catch (e) {
      const x = e as { code?: number | string; stdout?: string; stderr?: string };
      throw new Error(`hero_hw_over.py failed (exit ${String(x.code)})\n${x.stdout ?? ''}\n${x.stderr ?? ''}`);
    }
    expect(out.trim()).toBe('hero_hw_over: selftest OK');
  }, 60_000);

  it('names the rifleman\'s rear hand on every key of the kneeling shot', () => {
    for (const k of ['mv_kneel_fire_k1', 'mv_kneel_fire_k2', 'mv_kneel_fire_k3']) {
      expect(named.rifleman[k]?.also?.length, k).toBeGreaterThan(0);
    }
  });

  it.each(Object.keys(named))('%s: every named fist is in the over cell, and every front row draws it', (cls) => {
    const s = sheet(cls);
    expect(s?.bladeHold?.overRow, 'an over band').toBeDefined();
    for (const [frame, row] of Object.entries(named[cls])) {
      const i = s.poses.indexOf(frame);
      expect(i, `${frame} is a frame of the sheet`).toBeGreaterThanOrEqual(0);
      const r = (row.r ?? R) + 2;
      if (row.fist) {
        expect(s.grips[frame].z, `${frame}: \`fist\` is for a base rod behind the figure`).toBe('back');
        expect(overNear(s, i, s.grips[frame].x, s.grips[frame].y, 6), `${frame}: px at the recorded fist`).toBeGreaterThan(8);
      }
      for (const [x, y] of row.also ?? []) expect(overNear(s, i, x, y, r), `${frame}: px at ${x},${y}`).toBeGreaterThan(8);
      const front = s.bladeHold!.groups.filter((g) => g.frames[frame]?.z === 'front');
      expect(front.length, `${frame}: a front row`).toBeGreaterThan(0);
      for (const g of front) expect(g.frames[frame].over, `${frame}: ${g.name}`).toBe(true);
    }
  });
});
