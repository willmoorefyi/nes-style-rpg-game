/**
 * Abilities step A4b (docs/REMIX_ABILITIES_PLAN.md 6.3, 12.13): Rage. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { abilityBattle, step, tame, turnOf } from '../../../helpers/remixAbilityBattle.js';
import { installRemix } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const BSK = 'party_1';
const rage = (id: string) => (id === BSK ? { type: 'ability' as const, actorId: BSK, abilityId: 'rage' } : null);

describe('Rage', () => {
  it('the record: the berserker, strikes x1.6, damage taken x1.3', () => {
    expect(RemixWorld.rules!.battle!.abilities!.find((a) => a.id === 'rage')).toMatchObject(
      { classes: ['berserker'], effect: 'rage', target: 'self', attack: 1.6, taken: 1.3 });
  });

  it('it costs the turn it starts; then the berserker deals x1.6, takes x1.3 and shows RAGE', () => {
    const m = abilityBattle(5, [tame('ogre'), tame('ogre')]);
    const a = turnOf(m, BSK, rage);
    expect(a.abilityName).toBe('Rage');
    expect(a.damageEvents).toEqual([]);
    expect(a.messages[0].text).toBe(`${m.allParty[1].name} rages!`);
    expect(m.marks.isRaging(BSK)).toBe(true);
    expect(m.marks.strike(BSK)).toBeCloseTo(1.6);
    expect(m.marks.taken(BSK)).toBeCloseTo(1.3);
    expect(m.marks.tag(BSK)).toBe('RAGE');
    expect(m.marks.strike('party_0')).toBe(1);
  });

  it('a raging berserker never reaches the menu: each turn is a Fight on a living enemy, and Rage cannot be taken twice', () => {
    const m = abilityBattle(5, [tame('ogre'), tame('ogre')]);
    turnOf(m, BSK, rage);
    const struck = new Set<string>();
    for (let i = 0; i < 12; i++) {
      const a = turnOf(m, BSK, (id) => { expect(id).not.toBe(BSK); return null; });
      expect(a.command).toMatchObject({ type: 'fight', actorId: BSK });
      struck.add(a.command!.targetId!);
    }
    expect(struck.size).toBe(2);
    expect(m.abilityBlock(BSK, 'rage')).toBe('-');
  });

  it('raging strikes average about x1.6 of plain ones', () => {
    const mean = (raging: boolean): number => {
      const m = abilityBattle(5, [tame('ogre')], 11);
      if (raging) turnOf(m, BSK, rage);
      let sum = 0, n = 0;
      while (n < 150) {
        const a = turnOf(m, BSK, (id) => (id === BSK ? { type: 'fight', actorId: BSK, targetId: 'enemy_0' } : null));
        if (a.missed) continue;
        sum += a.damageEvents.reduce((s, e) => s + e.damage, 0); n++;
      }
      return sum / n;
    };
    const ratio = mean(true) / mean(false);
    expect(ratio).toBeGreaterThan(1.45);
    expect(ratio).toBeLessThan(1.75);
  });

  it('a fall ends it', () => {
    const m = abilityBattle(5, [tame('ogre')]);
    turnOf(m, BSK, rage);
    m.allParty[1].currentHp = 1;
    m.allParty.forEach((c, k) => { if (k !== 1) c.currentHp = 0; });
    for (let i = 0; i < 400 && m.allParty[1].currentHp > 0 && !m.isOver; i++) {
      try { step(m); } catch { break; }
    }
    expect(m.allParty[1].currentHp).toBe(0);
    expect(m.marks.isRaging(BSK)).toBe(false);
  });
});
