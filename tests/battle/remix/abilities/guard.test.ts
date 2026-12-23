/**
 * Abilities step A4b (docs/REMIX_ABILITIES_PLAN.md 6.3, 12): the knight's Cover (passive) and Sentinel. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { abilityBattle, step, tame, turnOf } from '../../../helpers/remixAbilityBattle.js';
import { installRemix } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const KNT = 'party_0';
const record = (id: string) => RemixWorld.rules!.battle!.abilities!.find((a) => a.id === id);
const covers = (text: string): boolean => / covers /.test(text);

describe('Cover', () => {
  it('the record: the knight, passive, an ally under 25 % HP, half the time', () => {
    expect(record('cover')).toMatchObject({ classes: ['knight'], effect: 'cover', passive: true, threshold: 0.25, chance: 0.5 });
  });

  it('about half of the strikes at an ally under 25 % HP land on the knight; none while every ally is above it', () => {
    const run = (low: boolean): { covered: number; aimed: number } => {
      const m = abilityBattle(5, [tame('ogre'), tame('ogre')], 9);
      let covered = 0, aimed = 0;
      for (let i = 0; i < 1500; i++) {
        m.allParty.forEach((c, k) => { c.currentHp = k === 0 || !low ? c.maxHp : Math.floor(c.maxHp * 0.2); });
        const a = step(m);
        if (!a.isEnemy || a.command?.type !== 'fight' || a.command.targetId === KNT) continue;
        aimed++;
        if (a.messages.some((l) => covers(l.text))) {
          covered++;
          expect(a.damageEvents.every((e) => e.targetId === KNT)).toBe(true);
        } else expect(a.damageEvents.every((e) => e.targetId === a.command!.targetId)).toBe(true);
      }
      return { covered, aimed };
    };
    const low = run(true), high = run(false);
    expect(low.aimed).toBeGreaterThan(150);
    expect(low.covered / low.aimed).toBeGreaterThan(0.4);
    expect(low.covered / low.aimed).toBeLessThan(0.6);
    expect(high.covered).toBe(0);
  });

  it('a knight that cannot act covers nobody, and Cover has no menu command', () => {
    const m = abilityBattle(5, [tame('ogre'), tame('ogre')], 9);
    expect(m.submit({ type: 'ability', actorId: KNT, abilityId: 'cover' })).toBe(false);
    for (let i = 0; i < 400; i++) {
      m.allParty.forEach((c, k) => { c.currentHp = k === 0 ? c.maxHp : Math.floor(c.maxHp * 0.2); });
      m.allParty[0].statusTracker.apply('sleep');
      expect(step(m).messages.some((l) => covers(l.text))).toBe(false);
    }
  });
});

describe('Sentinel', () => {
  it('the record: the knight, cooldown 5, the knight takes x0.7', () => {
    expect(record('sentinel')).toMatchObject({ classes: ['knight'], effect: 'sentinel', target: 'self', cooldown: 5, taken: 0.7 });
  });

  it('it costs the turn; until the knight\'s next turn every single strike at an ally lands on the knight at x0.7', () => {
    let moved = 0;
    for (const seed of [3, 4, 5, 6]) {
      const m = abilityBattle(5, [tame('ogre'), tame('ogre'), tame('ogre')], seed);
      const a = turnOf(m, KNT, (id) => (id === KNT ? { type: 'ability', actorId: KNT, abilityId: 'sentinel' } : null));
      expect(a.abilityName).toBe('Sentinel');
      expect(a.damageEvents).toEqual([]);
      expect(m.marks.isSentinel(KNT)).toBe(true);
      expect(m.marks.tag(KNT)).toBe('SENT');
      expect(m.marks.taken(KNT)).toBeCloseTo(0.7);
      expect(m.abilities.turnsLeft(KNT, 'sentinel')).toBe(5);
      for (;;) {
        const next = step(m);
        if (next.actorId === KNT) break;
        if (!next.isEnemy || next.command?.type !== 'fight') continue;
        expect(next.damageEvents.every((e) => e.targetId === KNT)).toBe(true);
        if (next.command.targetId !== KNT) { moved++; expect(next.messages.some((l) => covers(l.text))).toBe(true); }
      }
      expect(m.marks.isSentinel(KNT)).toBe(false);   // its next turn took the stage
      expect(m.abilityBlock(KNT, 'sentinel')).toMatch(/^\dT$/);   // cooling down
    }
    expect(moved).toBeGreaterThan(0);
  });
});
