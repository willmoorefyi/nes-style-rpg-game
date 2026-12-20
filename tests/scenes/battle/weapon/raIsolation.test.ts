/**
 * Pass RA isolation (docs/REMIX_ATTACK_PLAN.md 6, last paragraph): the classic 12 do not change. For each classic
 * class and every weapon it can equip (and bare hands) the resolved profile, the drawn keys and the frames a Fight
 * shows equal the table pinned before the moves existed (tests/fixtures/ra/classicAttack.json), and the path of a
 * Fight is still drawn at random from lunge, dash and leap with each path's own timing (the last block was added with
 * the moves: the controller now asks the party view for a move, and a classic class has none).
 * The variants of the same paragraph (a fallback move, bare hands) are in raMoves.test.ts, on fixture moves.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolveMove } from '../../../../src/data/attackMoves.js';
import { CLASSIC, MOTION, classicTable, weaponsOf } from '../../../helpers/raIsolation.js';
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

  it.each(CLASSIC)('%s: with the party view answering for the live data, every weapon keeps the random path and its timing', (cls) => {
    const frames = { lunge: 24, dash: 15, leap: 28 } as const;
    for (const w of [...weaponsOf(cls), null]) {
      for (const [r, style] of [[0, 'lunge'], [0.5, 'dash'], [0.99, 'leap']] as const) {
        const asked: number[] = [];
        const party = { moveOf: (i: number) => { asked.push(i); return resolveMove(MOTION, cls, w?.family ?? null); } };
        const h = fightHarness(() => r, party);
        expect(h.advance(), `${cls} ${w?.id} ${style}`).toBe(frames[style]);
        expect(h.ctrl.attackStyle, `${cls} ${w?.id}`).toBe(style);
        expect(h.ctrl.attack.move).toBeNull();
        expect(asked).toEqual([0]);
      }
    }
  });
});
