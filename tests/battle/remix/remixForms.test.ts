/**
 * Step B6 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 14): a form chain on the Remix ATB machine. The classic rules hold at the
 * turn boundary: a form's floor stops the hit that reaches it, the change comes with that action, the new form acts at
 * once (the arrival turn) with its statuses gone, the crack is said before the Core, and the chain runs F1 to F4.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { formChain } from '../../../src/battle/bossForms.js';
import type { StagedAction } from '../../../src/battle/remix/remixTurn.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import { ENEMIES, SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { CHAOS_FORMS } from '../../helpers/chaosBattle.js';
import { runAtbBattle } from '../../helpers/remixAtb.js';
import { chooseChaosAtb, runChaosAtb } from '../../helpers/remixChaos.js';
import { installRemix, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

interface Change { from: string; to: string; hpBefore: number; floor: number; hpAfter: number; next?: StagedAction; statuses: number }

/** One Chaos fight, every form change with the field around it. */
function watch(seed: number, sleep = false): { changes: Change[]; outcome: string } {
  const root = remixEnemy(enemyCopy('chaos'), RemixWorld.rules);
  const forms = formChain([root], ENEMIES).map((e) => remixEnemy(structuredClone(e), RemixWorld.rules));
  const changes: Change[] = [];
  let open: Change | null = null, hp = root.stats.hp, floor = 0;
  const r = runAtbBattle(remixParty('S', 8, 40), [root], SPELLS, 'sensible', mulberry32(seed), {
    forms, choose: (m, id) => chooseChaosAtb(m, id, 'typical'),
    onAction: (a, m) => {
      const e = m.allEnemies[0];
      if (open) { open.next = a; open = null; }
      if (a.formChange) {
        open = { from: a.formChange.from, to: a.formChange.to, hpBefore: hp, floor, hpAfter: e.currentHp, statuses: e.status.getAll().length };
        changes.push(open);
      }
      const next = e.data.bossPhases?.find((p) => p.form && e.currentHp > Math.ceil(p.hpThreshold * e.data.stats.hp));
      floor = next ? Math.ceil(next.hpThreshold * e.data.stats.hp) : 0;
      hp = e.currentHp;
      if (sleep && !a.formChange && e.currentHp > 0) e.status.apply('blind');   // a status on the form, to see it cleared
    },
  });
  return { changes, outcome: r.outcome };
}

describe('a form chain on the ATB machine (step B6)', () => {
  it('runs F1 to F4 in order, one change an action, each with the action that reached its floor', () => {
    for (const seed of [11, 12, 13, 14, 15, 16]) {
      const { changes } = watch(seed);
      expect(changes.length).toBeGreaterThan(0);
      changes.forEach((c, i) => {
        expect([c.from, c.to]).toEqual([CHAOS_FORMS[i], CHAOS_FORMS[i + 1]]);
        expect(c.hpBefore).toBeGreaterThan(c.floor);   // the floor was reached by this action, and no hit went under it
      });
    }
  });

  it('gives the new form its arrival turn: the next action on stage is the boss\'s own', () => {
    const { changes } = watch(21);
    const settled = changes.filter((c) => c.next);
    expect(settled.length).toBeGreaterThan(0);
    for (const c of settled) expect(c.next).toMatchObject({ actorId: 'enemy_0', isEnemy: true });
  });

  it('clears the old form\'s statuses at the change', () => {
    const { changes } = watch(31, true);
    expect(changes.length).toBeGreaterThan(0);
    for (const c of changes) expect(c.statuses).toBe(0);
  });

  it('says the crack before the Core in every seed, and the forms come in chain order', () => {
    for (let s = 1; s <= 25; s++) {
      const r = runChaosAtb(s, 'typical');
      expect(r.formOrder).toEqual(CHAOS_FORMS.slice(0, r.formOrder.length));
      if (r.reachedF4) expect(r.crackBeforeF4).toBe(true);
      expect(r.arrivals).toBe(r.formOrder.length - 1);
    }
  });
});
