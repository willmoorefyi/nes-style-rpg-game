/**
 * Pass RA isolation (docs/REMIX_ATTACK_PLAN.md 6, last paragraph): the classic 12 do not change. For each classic
 * class and every weapon it can equip (and bare hands) the resolved profile, the drawn keys and the frames a Fight
 * shows equal the table pinned before the moves existed (tests/fixtures/ra/classicAttack.json), and the path of a
 * Fight is still drawn at random from lunge, dash and leap with each path's own timing.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { CLASSIC, classicTable, weaponsOf } from '../../../helpers/raIsolation.js';
import { fightHarness } from '../../../helpers/fightHarness.js';

const PINNED = JSON.parse(readFileSync('tests/fixtures/ra/classicAttack.json', 'utf-8')) as Record<string, Record<string, string>>;

describe('pass RA isolation: the classic 12 play what they played before the moves', () => {
  it('the pinned table covers every classic class, every weapon it can equip, and bare hands', () => {
    expect(Object.keys(PINNED)).toEqual(CLASSIC);
    expect(CLASSIC).toHaveLength(12);
    for (const cls of CLASSIC) {
      expect(Object.keys(PINNED[cls]), cls).toEqual([...weaponsOf(cls).map((w) => w.id), 'unarmed']);
    }
  });

  it.each(CLASSIC)('%s: profile, keys and frames of every weapon equal the pinned rows', (cls) => {
    expect(classicTable()[cls]).toEqual(PINNED[cls]);
  });

  it('no classic row plays through the global fallback', () => {
    const fell = Object.entries(PINNED).flatMap(([c, rows]) => Object.entries(rows).filter(([, r]) => r.includes('!')).map(([w]) => `${c}/${w}`));
    expect(fell).toEqual([]);
  });

  it.each([[0, 'lunge', 24], [0.5, 'dash', 15], [0.99, 'leap', 28]] as const)(
    'the path rule: rng %s draws %s, and the action resolves %i frames into the advance', (r, style, frames) => {
      const h = fightHarness(() => r);
      expect(h.advance()).toBe(frames);
      expect(h.ctrl.attackStyle).toBe(style);
    });
});
