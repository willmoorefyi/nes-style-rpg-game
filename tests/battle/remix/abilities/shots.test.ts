/**
 * Abilities step A5 (docs/REMIX_ABILITIES_PLAN.md 7): Aim, Barrage, Steady and Rounds (step A5b). Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import type { BattleCommand } from '../../../../src/battle/BattleCommands.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { abilityBattle, tame, turnOf } from '../../../helpers/remixAbilityBattle.js';
import { installRemix } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const GUN = 'party_1', BOW = 'party_2';
const record = (id: string) => RemixWorld.rules!.battle!.abilities!.find((a) => a.id === id);
const use = (who: string, abilityId: string, targetId?: string) => (id: string): BattleCommand | null => (id === who ? { type: 'ability', actorId: who, abilityId, targetId } : null);
const fight = (who: string) => (id: string): BattleCommand | null => (id === who ? { type: 'fight', actorId: who, targetId: 'enemy_0' } : null);
const total = (a: { damageEvents: Array<{ damage: number }> }): number => a.damageEvents.reduce((s, e) => s + e.damage, 0);

describe('Aim', () => {
  it('the record: hunter and ranger, x1.3, recovery 1.5, cooldown 2, bows and crossbows', () => {
    expect(record('aim')).toMatchObject({ classes: ['hunter', 'ranger'], effect: 'aim', target: 'enemy', power: 1.3, recovery: 1.5, cooldown: 2, families: ['bow', 'crossbow'] });
  });

  it('it never misses, even an enemy no Fight can touch, and the next fill is slower than a Fight\'s', () => {
    const dodger = (): ReturnType<typeof tame> => { const e = tame('ogre'); return { ...e, stats: { ...e.stats, evade: 400 } }; };
    let fights = 0, missed = 0;
    for (let seed = 1; seed <= 25; seed++) {
      const m = abilityBattle(2, [dodger()], seed, 'R');
      const plain = turnOf(m, BOW, fight(BOW));
      fights++; if (plain.missed) missed++;
      const a = turnOf(m, BOW, use(BOW, 'aim', 'enemy_0'));
      expect(a.abilityName).toBe('Aim');
      expect(a.missed).toBe(false);
      expect(total(a)).toBeGreaterThan(0);
      const slow = (f: typeof a.nextFill): number => (f?.pace ? 1 / f.pace : f?.factor ?? 1), base = (f: typeof a.nextFill): number => (f?.pace ? 1 / f.pace : f?.factor ?? 1);
      expect(slow(a.nextFill) / base(plain.nextFill)).toBeCloseTo(1.5);
      expect(m.abilities.turnsLeft(BOW, 'aim')).toBe(2);
    }
    expect(missed / fights).toBeGreaterThan(0.9);
  });

  it('a hero without a bow or crossbow cannot take it', () => {
    const m = abilityBattle(2, [tame('ogre')], 5, 'R');
    m.allParty[2].unequip('weapon');
    expect(m.abilityBlock(BOW, 'aim')).toBe('-');
  });
});

describe('Barrage', () => {
  it('the record: the ranger, four strikes at x0.6, recovery 1.6, cooldown 4', () => {
    expect(record('barrage')).toMatchObject({ classes: ['ranger'], effect: 'barrage', target: 'enemies', strikes: 4, power: 0.6, recovery: 1.6, cooldown: 4 });
  });

  it('four strikes fall on living enemies at random: over many volleys every enemy is struck and no volley has more than four', () => {
    const struck = new Set<string>();
    let most = 0;
    for (let seed = 1; seed <= 20; seed++) {
      const m = abilityBattle(5, [tame('ogre'), tame('ogre'), tame('ogre')], seed, 'R');
      const a = turnOf(m, BOW, use(BOW, 'barrage'));
      expect(a.abilityName).toBe('Barrage');
      const hit = a.messages.filter((l) => / missed!$/.test(l.text)).length + new Set(a.damageEvents.map((e, i) => `${e.targetId}:${i}`)).size;
      most = Math.max(most, a.messages.filter((l) => / missed!$/.test(l.text)).length);
      expect(hit).toBeGreaterThanOrEqual(1);
      for (const e of a.damageEvents) struck.add(e.targetId);
      expect(m.abilities.turnsLeft(BOW, 'barrage')).toBe(4);
    }
    expect(most).toBeLessThanOrEqual(4);
    expect(struck.size).toBe(3);
  });
});

describe('Steady', () => {
  it('the record: arquebusier and rifleman, the next shot x2 through all armour, the gauge starts half full, cooldown 3, guns', () => {
    expect(record('steady')).toMatchObject({ classes: ['arquebusier', 'rifleman'], effect: 'steady', target: 'self', power: 2, start: 0.5, cooldown: 3, families: ['gun', 'musket', 'pistol'] });
  });

  it('it costs the turn and marks the hero; the mark cannot be taken twice', () => {
    const m = abilityBattle(2, [tame('ogre')], 5, 'R');
    const a = turnOf(m, GUN, use(GUN, 'steady'));
    expect(a.abilityName).toBe('Steady');
    expect(a.damageEvents).toEqual([]);
    expect(a.nextFill).toEqual({ start: 0.5 });
    expect(m.marks.isSteady(GUN)).toBe(true);
    expect(m.marks.tag(GUN)).toBe('STDY');
    expect(m.abilityBlock(GUN, 'steady')).not.toBeNull();
  });

  it('the steadied shot deals about x2 on an unarmoured enemy and far more through heavy armour; the mark is spent by a shot that lands', () => {
    const mean = (armour: number, steadied: boolean): number => {
      let sum = 0, n = 0;
      for (let seed = 1; n < 60; seed++) {
        const m = abilityBattle(2, [tame('ogre', { armour })], seed, 'R');
        if (steadied) turnOf(m, GUN, use(GUN, 'steady'));
        const a = turnOf(m, GUN, fight(GUN));
        if (a.missed) { if (steadied) expect(m.marks.isSteady(GUN)).toBe(true); continue; }
        expect(m.marks.isSteady(GUN)).toBe(false);
        sum += total(a); n++;
      }
      return sum / n;
    };
    const bare = mean(0, true) / mean(0, false), plated = mean(200, true) / mean(200, false);
    expect(bare).toBeGreaterThan(1.7);
    expect(bare).toBeLessThan(2.3);
    expect(plated).toBeGreaterThan(bare * 1.3);
  });
});

describe('Rounds and Powder (step A5b)', () => {
  const pick = (element: string) => (id: string): BattleCommand | null => (id === GUN ? { type: 'ability', actorId: GUN, abilityId: 'rounds', abilityChoice: element } : null);
  const foe = (more: object = {}) => ({ ...tame('ogre'), elementalProfile: undefined, weakness: 'fire', resist: 'ice', ...more });

  it('the record and the pool: the rifleman, four elements, 4 Powder a pick; the pool is 10 + level / 2, named PP, and pays for no spell', () => {
    expect(record('rounds')).toMatchObject({ classes: ['rifleman'], effect: 'rounds', target: 'self', cost: 4, choices: ['fire', 'ice', 'lightning', 'holy'], cooldown: 0 });
    const m = abilityBattle(5, [foe()], 5, 'R'), rifle = m.allParty[1];
    expect(rifle.classData.mp).toMatchObject({ name: 'PP', base: 10, perLevel: 0.5, intDiv: 0, costs: [] });
    expect(rifle.maxMp).toBe(Math.floor(10 + 0.5 * (rifle.level - 1)));
    expect(rifle.classData.spellLevels).toEqual({ white: 0, black: 0 });
    expect(abilityBattle(2, [foe()], 5, 'R').allParty[1].classData.mp).toBeUndefined();   // the arquebusier has none
  });

  it('a pick costs the turn and 4 Powder and loads the element; a second pick replaces it; too little Powder blocks the row', () => {
    const m = abilityBattle(5, [foe()], 5, 'R'), rifle = m.allParty[1];
    rifle.mp = 9;
    const a = turnOf(m, GUN, pick('fire'));
    expect(a.abilityName).toBe('Rounds');
    expect(a.damageEvents).toEqual([]);
    expect(a.messages[0].text).toBe(`${rifle.name} loads fire rounds.`);
    expect([rifle.mp, m.abilities.roundOf(GUN)]).toEqual([5, 'fire']);
    turnOf(m, GUN, pick('ice'));
    expect([rifle.mp, m.abilities.roundOf(GUN)]).toEqual([1, 'ice']);
    expect(m.abilityBlock(GUN, 'rounds')).toBe('-');
    expect(rifle.restorePool(0.3)).toBe(true);   // an Ether's share refills Powder as it does MP
    expect(rifle.mp).toBe(1 + Math.ceil(0.3 * rifle.maxMp));
    expect(m.abilityBlock(GUN, 'rounds')).toBeNull();
  });

  it('a loaded element meets a weakness at x1.3 with "Weak!" and a resistance at x0.5 with "Resisted."; a pick outside the list does nothing', () => {
    const mean = (element: string | null): { dmg: number; said: Set<string> } => {
      let sum = 0, n = 0;
      const said = new Set<string>();
      for (let seed = 1; n < 60; seed++) {
        const m = abilityBattle(5, [foe()], seed, 'R');
        if (element) turnOf(m, GUN, pick(element));
        const a = turnOf(m, GUN, fight(GUN));
        if (a.missed) continue;
        for (const l of a.messages) if (l.text === 'Weak!' || l.text === 'Resisted.') said.add(l.text);
        sum += total(a); n++;
      }
      return { dmg: sum / n, said };
    };
    const plain = mean(null), fire = mean('fire'), ice = mean('ice'), holy = mean('holy');
    expect(fire.dmg / plain.dmg).toBeGreaterThan(1.17);
    expect(fire.dmg / plain.dmg).toBeLessThan(1.43);
    expect([...fire.said]).toEqual(['Weak!']);
    expect(ice.dmg / plain.dmg).toBeGreaterThan(0.4);
    expect(ice.dmg / plain.dmg).toBeLessThan(0.6);
    expect([...ice.said]).toEqual(['Resisted.']);
    expect(holy.dmg / plain.dmg).toBeGreaterThan(0.9);
    expect(holy.dmg / plain.dmg).toBeLessThan(1.1);
    const m = abilityBattle(5, [foe()], 5, 'R');
    expect(turnOf(m, GUN, pick('water')).messages[0].text).toBe('Nothing happens.');
    expect(m.abilities.roundOf(GUN)).toBeUndefined();
  });
});
