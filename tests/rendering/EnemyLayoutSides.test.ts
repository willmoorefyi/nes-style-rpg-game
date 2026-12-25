/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16): the two-sided enemy layout of a Surrounded
 * fight: the split, the one-enemy rule, and the fit of the formations of nine and of the huge sizes.
 */
import { describe, expect, it } from 'vitest';
import { computeEnemyLayoutAi, type EnemyBox, type EnemyBoxInput, type EnemySizeClass } from '../../src/rendering/EnemyLayoutAi.js';
import { SIDE_AREA, SIDE_PARTY_X, computeSurroundedLayout, splitSides, surroundedFits } from '../../src/rendering/EnemyLayoutSides.js';

const BOX: Record<EnemySizeClass, number> = { small: 160, medium: 200, large: 256, huge: 384, boss: 400, titan: 600 };
const box = (size: EnemySizeClass, rear = false): EnemyBoxInput => ({ size, w: BOX[size], h: BOX[size], ...(rear ? { rear } : {}) });
const many = (n: number, size: EnemySizeClass): EnemyBoxInput[] => Array.from({ length: n }, () => box(size));
const rect = (b: EnemyBox) => ({ l: b.x - b.w / 2, r: b.x + b.w / 2, t: b.feetY - b.h, btm: b.feetY });

/** Lays the formation out and checks every box inside its side's area, no two of a side overlapping. */
function check(input: EnemyBoxInput[]) {
  const { boxes, sides } = computeSurroundedLayout(input);
  expect(boxes).toHaveLength(input.length);
  for (const side of ['left', 'right'] as const) {
    const rs = boxes.filter((_, i) => sides[i] === side).map(rect);
    for (const r of rs) {
      expect(r.l).toBeGreaterThanOrEqual(SIDE_AREA.x0);
      expect(r.r).toBeLessThanOrEqual(SIDE_AREA.x1);
      expect(r.t).toBeGreaterThanOrEqual(SIDE_AREA.y0);
      expect(r.btm).toBeLessThanOrEqual(SIDE_AREA.y1);
    }
    for (let i = 0; i < rs.length; i++) for (let j = i + 1; j < rs.length; j++) {
      const a = rs[i], b = rs[j];
      expect(a.l < b.r && b.l < a.r && a.t < b.btm && b.t < a.btm, `${side} ${i} and ${j} overlap`).toBe(false);
    }
  }
  expect(surroundedFits(input)).toBe(true);
  return { boxes, sides };
}

describe('the split of a Surrounded formation', () => {
  it('one enemy stands on the left alone', () => {
    expect(splitSides([box('large')])).toEqual(['left']);
    const { boxes } = check([box('large')]);
    expect(boxes[0]).toEqual(computeEnemyLayoutAi([box('large')], SIDE_AREA)[0]);
  });
  it('two enemies take a side each; an odd one goes left', () => {
    expect(splitSides(many(2, 'small'))).toEqual(['left', 'right']);
    expect(splitSides(many(3, 'small'))).toEqual(['left', 'right', 'left']);
    expect(splitSides(many(9, 'small')).filter((s) => s === 'left')).toHaveLength(5);
  });
  it('the widest are dealt first, so the sides weigh about the same: a huge enemy and one small face three small ones', () => {
    const sides = splitSides([box('small'), box('small'), box('huge'), box('small'), box('small')]);
    expect(sides).toEqual(['right', 'right', 'left', 'right', 'left']);   // 384 + 160 against 480
    // two ogres and their mage: an ogre and the mage on one side, the other ogre across
    expect(splitSides([box('large'), box('large', true), box('large')])).toEqual(['left', 'right', 'left']);
  });
  it('the area of a side stops short of the party\'s line', () => {
    expect(SIDE_AREA.x1).toBeLessThan(SIDE_PARTY_X - 80);
  });
});

describe('the fit', () => {
  it('nine small, nine medium and nine large enemies fit on the two sides', () => {
    for (const size of ['small', 'medium', 'large'] as const) check(many(9, size));
  });
  it('nine small enemies stand at full size (two columns a side)', () => {
    const { boxes } = check(many(9, 'small'));
    expect(new Set(boxes.map((b) => b.scaleFactor))).toEqual(new Set([1]));
  });
  it('the huge sizes: one, two, and two with small ones', () => {
    check([box('huge')]);
    const two = check(many(2, 'huge'));
    expect(two.sides).toEqual(['left', 'right']);
    expect(two.boxes.map((b) => b.scaleFactor)).toEqual([1, 1]);
    check([box('huge'), box('huge'), ...many(4, 'small')]);
    check([box('huge'), ...many(8, 'small')]);
  });
  it('a rear line stands behind its side\'s front (further from the party)', () => {
    const { boxes, sides } = check([box('large'), box('medium', true), box('large'), box('medium', true)]);
    for (const side of ['left', 'right'] as const) {
      const own = boxes.map((b, i) => ({ b, i })).filter((x) => sides[x.i] === side);
      const rear = own.filter((x) => x.i % 2 === 1), front = own.filter((x) => x.i % 2 === 0);
      for (const r of rear) for (const f of front) expect(r.b.x).toBeLessThan(f.b.x);
    }
  });
});
