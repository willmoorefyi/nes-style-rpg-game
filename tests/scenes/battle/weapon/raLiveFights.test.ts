/**
 * Pass RA-F, A1 (docs/REMIX_ATTACK_PLAN.md "RA-F"): the classes that were live before a move could have more than
 * three keys or present on a later step (legionnaire, centurion, hunter, ranger, barbarian) show the same frames in a
 * Fight as they did then. The table (tests/fixtures/ra/liveFights.json) was written from the code as it stood before
 * that change: every frame of a hit and of a miss with one weapon a family and bare hands, through the real
 * controller, timeline, stage and party view (tests/helpers/raLiveFights.ts). A row that changes here is a change of
 * what the player sees; re-pin only for a change that is meant. A class that went live later (the berserker) has its
 * rows from the day its sheet landed.
 */
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { setClassCopies } from '../../../../src/data/classRows.js';
import { setWeaponOverlay } from '../../../../src/core/weaponOverlay.js';
import { loadRealRegistries } from '../../../helpers/realData.js';
import { CLASSES, MOTION } from '../../../helpers/raIsolation.js';
import { DUAL_CLASSES, FIGHT_FAMILIES, LIVE_CLASSES, fightRows, weaponOfFamily } from '../../../helpers/raLiveFights.js';

const PINNED = JSON.parse(readFileSync('tests/fixtures/ra/liveFights.json', 'utf-8')) as Record<string, Record<string, string[]>>;

beforeAll(async () => { await loadRealRegistries(); setClassCopies(CLASSES); });
afterEach(() => { setWeaponOverlay(null); vi.restoreAllMocks(); });

describe('pass RA-F: the live classes\' Fights are frame for frame what they were', () => {
  it('the pinned table covers the live classes, a weapon of six families and bare hands, a hit and a miss', () => {
    expect(Object.keys(PINNED)).toEqual([...LIVE_CLASSES]);
    for (const cls of LIVE_CLASSES) expect(Object.keys(MOTION.attackMoves ?? {}), cls).toContain(cls);
    expect(Object.keys(PINNED.legionnaire)).toHaveLength((FIGHT_FAMILIES.length + 1) * 2);
    for (const cls of DUAL_CLASSES) expect(Object.keys(PINNED[cls]), cls).toHaveLength((FIGHT_FAMILIES.length + 1) * 4);     // also with an off-hand axe
  });

  it.each(LIVE_CLASSES)('%s: every pinned Fight plays the same rows', (cls) => {
    const axe = weaponOfFamily('axe');
    for (const [name, rows] of Object.entries(PINNED[cls])) {
      const [held, outcome] = name.split('/') as [string, 'hit' | 'miss'];
      const [w, off] = held.split('+');
      const weapon = w === 'unarmed' ? null : FIGHT_FAMILIES.map(weaponOfFamily).find((x) => x.id === w)!;
      expect(fightRows({ cls, weapon, off: off ? axe : undefined, outcome }), `${cls} ${name}`).toEqual(rows);
    }
  });
});
