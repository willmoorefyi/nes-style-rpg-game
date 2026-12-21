/**
 * Pass RA, first feedback round (docs/agents/heroes.md, "The off hand's fist patch"; importer:
 * assets-src/gen/hero_hw_dual_over.py): the off-over band of the built hero atlas. Every frame of a dual class
 * whose off grip is on the front layer has an off fist patch (`grips.<frame>.off.over`), cut from the frame's own
 * body px at the frame's column of the band at `offOverRow`, which lies after every sheet of its page; no other frame
 * and no other sheet has one.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import { readRgbaPng, type RgbaImage } from '../helpers/pngAlpha.js';

/** The fields of a built `@hw` sheet this test reads (the importer's contract with the engine's reader). */
interface OffGrip { x: number; y: number; a: number; z: 'front' | 'back'; over?: boolean }
interface Sheet {
  page: number; row: number; fistRow: number; cols: number; poses: string[]; offOverRow?: number;
  grips?: Record<string, { off?: OffGrip }>; bladeHold?: { overRow?: number };
}
const meta = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const recipes = parse(readFileSync('assets-src/gen/hero_hw.yaml', 'utf8')) as Record<string, { renders?: { second_rod?: object }[] }>;
const motion = validateWeaponMotion(parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')));
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as {
  page: { file: string }; weapons: Record<string, { frames?: [number, number, number, number, number, number][] }>;
};
const CELL = 80;

const hw = Object.fromEntries(Object.entries(meta.sheets).filter(([id]) => id.endsWith('@hw'))
  .map(([id, s]) => [id.slice(0, -3), s as unknown as Sheet]));
/** The classes imported from two rods a figure. */
const dual = Object.keys(recipes).filter((c) => (recipes[c].renders ?? []).some((r) => r.second_rod) && hw[c]);
const offOf = (s: Sheet, f: string): OffGrip | undefined => s.grips?.[f]?.off;
const bands = (s: Sheet): number => Math.ceil(s.poses.length / s.cols);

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
function px(s: Sheet, row: number, i: number, x: number, y: number): [number, number, number, number] {
  const img = page(s.page);
  const at = (((row + Math.floor(i / s.cols)) * CELL + y) * img.width + (i % s.cols) * CELL + x) * 4;
  return [img.data[at], img.data[at + 1], img.data[at + 2], img.data[at + 3]];
}

describe('pass RA: the off hand\'s fist patch of a dual class', () => {
  it('every class with a dual move is imported from two rods and has an off-over band', () => {
    const dualMoves = Object.entries(motion.attackMoves ?? {}).filter(([, r]) => Object.values(r.moves).some((m) => m.place === 'dual')).map(([c]) => c);
    expect(dual).toContain('barbarian');
    for (const c of dualMoves) {
      expect(dual, c).toContain(c);
      expect(hw[c].offOverRow, c).toBeDefined();
    }
  });

  it.each(dual)('%s: every frame with a front-layer off grip has an off patch, and no other frame', (cls) => {
    const s = hw[cls];
    const front = s.poses.filter((f) => offOf(s, f)?.z === 'front');
    expect(front.length, 'front off grips').toBeGreaterThan(0);
    expect(front.some((f) => /^mv_.+_k\d$/.test(f)), 'on an attack key').toBe(true);
    for (const f of s.poses) {
      const off = offOf(s, f);
      if (off?.z === 'front') expect(off.over, f).toBe(true);
      else expect(off?.over, f).toBeUndefined();
    }
  });

  it.each(dual)('%s: a patch cell holds the fist\'s own px at the off grip, as the body cell draws them; any other cell is empty', (cls) => {
    const s = hw[cls];
    expect(s.offOverRow).toBeDefined();
    const row = s.offOverRow!;
    s.poses.forEach((f, i) => {
      const off = offOf(s, f);
      let n = 0, near = 0;
      for (let y = 0; y < CELL; y++) {
        for (let x = 0; x < CELL; x++) {
          const p = px(s, row, i, x, y);
          if (p[3] === 0) continue;
          n++;
          expect(p, `${f} ${x},${y}: the body's px`).toEqual(px(s, s.row, i, x, y));
          if (off && Math.hypot(x + 0.5 - off.x, y + 0.5 - off.y) <= 4) near++;
        }
      }
      if (!off?.over) { expect(n, `${f}: no patch`).toBe(0); return; }
      // a fist, not a body: a few dozen px, some of them on the grip point, all within a fist's reach of it
      expect(n, `${f} patch px`).toBeGreaterThanOrEqual(20);
      expect(n, `${f} patch px`).toBeLessThanOrEqual(160);
      expect(near, `${f}: px at the off grip`).toBeGreaterThan(0);
    });
  });

  // The user's report, 2026-12-21 ("the front axe is floating on top of his hand"): the patch must hide the handle
  // of whatever weapon the off hand holds, where the fist closes on it. A weapon's frame for the grip's angle step
  // is drawn with its own grip px on the off grip's point (heldPlacement.ts, place `off`, before the ground rule).
  it.each(dual)('%s: the patch box holds the off grip, and the patch covers every weapon\'s handle within 2 px of it', (cls) => {
    const s = hw[cls];
    const wpage = readRgbaPng(`assets/sprites/${weapons.page.file}`);
    s.poses.forEach((f, i) => {
      const off = offOf(s, f);
      if (!off?.over) return;
      const patch = new Set<number>();
      let x0 = CELL, y0 = CELL, x1 = -1, y1 = -1;
      for (let y = 0; y < CELL; y++) {
        for (let x = 0; x < CELL; x++) {
          if (px(s, s.offOverRow!, i, x, y)[3] === 0) continue;
          patch.add(y * CELL + x);
          x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y);
        }
      }
      expect(off.x >= x0 && off.x <= x1 + 1 && off.y >= y0 && off.y <= y1 + 1, `${f}: the grip (${off.x}, ${off.y}) in the patch box ${x0},${y0}..${x1},${y1}`).toBe(true);
      for (const [id, w] of Object.entries(weapons.weapons)) {
        if (!w.frames) continue;
        const [fx, fy, fw, fh, gx, gy] = w.frames[off.a];
        let bare = 0;
        for (let y = 0; y < fh; y++) {
          for (let x = 0; x < fw; x++) {
            if (wpage.data[((fy + y) * wpage.width + fx + x) * 4 + 3] === 0) continue;
            const cx = Math.round(off.x - gx) + x, cy = Math.round(off.y - gy) + y;     // the weapon px in the cell
            if (Math.hypot(cx + 0.5 - off.x, cy + 0.5 - off.y) > 2) continue;
            if (!patch.has(cy * CELL + cx)) bare++;
          }
        }
        expect(bare, `${f}, ${id}: handle px at the grip the fist does not cover`).toBeLessThanOrEqual(1);
      }
    });
  });

  it('the band is the last of its page: no sheet\'s row, fist row or over row lies at or below it; it fits the page', () => {
    for (const cls of dual) {
      const s = hw[cls];
      const row = s.offOverRow!;
      for (const [id, o] of Object.entries(hw)) {
        if (o.page !== s.page) continue;
        for (const r of [o.row, o.fistRow, o.bladeHold?.overRow]) {
          if (r !== undefined) expect(r + bands(o), `${id} band at ${r}`).toBeLessThanOrEqual(row);
        }
      }
      expect((row + bands(s)) * CELL, cls).toBeLessThanOrEqual((meta.pages ?? [])[s.page].h);
    }
  });

  it('a one-rod sheet has no off-over band', () => {
    for (const [cls, s] of Object.entries(hw)) if (!dual.includes(cls)) expect(s.offOverRow, cls).toBeUndefined();
  });
});
