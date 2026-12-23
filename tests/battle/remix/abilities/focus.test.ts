/**
 * Abilities step A4b (docs/REMIX_ABILITIES_PLAN.md 6.3, 12.11): Focus (monk two stacks, master three) and Burst. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import type { BattleCommand } from '../../../../src/battle/BattleCommands.js';
import { BattleMarks } from '../../../../src/battle/remix/remixMarks.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { abilityBattle, step, tame, turnOf } from '../../../helpers/remixAbilityBattle.js';
import { installRemix } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const MNK = 'party_2';
const record = (id: string) => RemixWorld.rules!.battle!.abilities!.find((a) => a.id === id);
const use = (abilityId: string, targetId?: string) => (id: string): BattleCommand | null => (id === MNK ? { type: 'ability', actorId: MNK, abilityId, targetId } : null);
const fight = (id: string): BattleCommand | null => (id === MNK ? { type: 'fight', actorId: MNK, targetId: 'enemy_0' } : null);
const total = (a: { damageEvents: { damage: number }[] }): number => a.damageEvents.reduce((s, e) => s + e.damage, 0);

describe('Focus', () => {
  it('the records: the monk banks two, the master three; +150 % a stack; taken x1.15; the next gauge starts half full', () => {
    expect(record('focus')).toMatchObject({ classes: ['monk'], effect: 'focus', stacks: 2, power: 1.5, taken: 1.15, start: 0.5, cooldown: 0 });
    expect(record('focus_m')).toMatchObject({ classes: ['master'], effect: 'focus', stacks: 3, power: 1.5, taken: 1.15, start: 0.5 });
  });

  it('the marks: a stack adds 150 % to the next Fight and is spent by it; the bank stops at its most; a hit takes one stack', () => {
    const marks = new BattleMarks(undefined);
    expect(marks.focus('h', 2, 1.5, 1.15)).toBe(1);
    expect(marks.taken('h')).toBeCloseTo(1.15);
    expect(marks.tag('h')).toBe('FOC1');
    expect(marks.focus('h', 2, 1.5, 1.15)).toBe(2);
    expect(marks.focus('h', 2, 1.5, 1.15)).toBe(2);
    expect(marks.strike('h', false)).toBe(1);   // a strike that is not the Fight neither gains nor spends
    expect(marks.focusStacks('h')).toBe(2);
    expect(marks.strike('h')).toBeCloseTo(4);
    expect(marks.focusStacks('h')).toBe(0);
    expect(marks.strike('h')).toBe(1);
    expect(marks.taken('h')).toBe(1);
    marks.focus('h', 2, 1.5, 1.15);
    marks.focus('h', 2, 1.5, 1.15);
    marks.hurt('h');
    expect(marks.focusStacks('h')).toBe(1);
    marks.hurt('h');
    expect(marks.focusStacks('h')).toBe(0);
    expect(marks.taken('h')).toBe(1);
  });

  it('Focus costs the turn, deals nothing, and the monk\'s next gauge starts at half', () => {
    const m = abilityBattle(3, [tame('ogre')]);
    const a = turnOf(m, MNK, use('focus'));
    expect(a.abilityName).toBe('Focus');
    expect(a.damageEvents).toEqual([]);
    expect(a.nextFill).toEqual({ start: 0.5 });
    expect(a.messages[0].text).toBe(`${m.allParty[2].name} focuses. (1)`);
  });

  it('an enemy\'s hit that takes HP takes a stack; the master banks three', () => {
    const m = abilityBattle(5, [tame('ogre'), tame('ogre'), tame('ogre')], 4);
    let most = 0, emptied = 0;
    for (let i = 0; i < 600; i++) {
      m.allParty.forEach((c) => { c.currentHp = c.maxHp; });
      const before = m.marks.focusStacks(MNK);
      const a = step(m, use('focus_m'));
      most = Math.max(most, m.marks.focusStacks(MNK));
      if (a.isEnemy && a.damageEvents.some((e) => e.targetId === MNK && e.damage > 0)) {
        const hits = a.damageEvents.filter((e) => e.targetId === MNK && e.damage > 0).length;
        expect(m.marks.focusStacks(MNK)).toBe(Math.max(0, before - hits));
        if (before > 0) emptied++;
      }
    }
    expect(most).toBe(3);
    expect(emptied).toBeGreaterThan(0);
  });

  it('a Fight on one stack averages about x2.5 of a plain one', () => {
    const mean = (focused: boolean): number => {
      const m = abilityBattle(3, [tame('ogre')], 21);
      let sum = 0, n = 0;
      while (n < 120) {
        if (focused) turnOf(m, MNK, use('focus'));
        const had = m.marks.focusStacks(MNK);
        const a = turnOf(m, MNK, fight);
        if (a.missed || (focused && (had !== 1 || m.marks.focusStacks(MNK) !== 0))) continue;
        // a hit between the two turns emptied the bank: `had` is read after Focus, so only the stretch to the Fight is open
        sum += total(a); n++;
      }
      return sum / n;
    };
    const ratio = mean(true) / mean(false);
    expect(ratio).toBeGreaterThan(2.2);
    expect(ratio).toBeLessThan(2.8);
  });
});

describe('Burst', () => {
  it('the record: the master, x(1 + 2 a stack), recovery 1.3, cooldown 3', () => {
    expect(record('burst')).toMatchObject({ classes: ['master'], effect: 'burst', target: 'enemy', power: 2, recovery: 1.3, cooldown: 3 });
  });

  it('it needs a stack: with none the command is refused and the menu row is blocked', () => {
    const m = abilityBattle(5, [tame('ogre')]);
    while (!m.ready.includes(MNK)) {
      for (const id of m.ready) m.submit({ type: 'defend', actorId: id });
      m.update(m.untilNext());
    }
    expect(m.abilityBlock(MNK, 'burst')).toBe('-');
    expect(m.submit({ type: 'ability', actorId: MNK, abilityId: 'burst', targetId: 'enemy_0' })).toBe(false);
  });

  it('it spends every stack on one strike, recovers at 1.3 and then cools for three turns', () => {
    const m = abilityBattle(5, [tame('ogre')], 8);
    const plain = turnOf(m, MNK, fight).nextFill?.factor ?? 1;   // the fists' own recovery
    for (;;) {
      turnOf(m, MNK, use('focus_m'));
      if (m.marks.focusStacks(MNK) < 1) continue;
      const a = turnOf(m, MNK, use('burst', 'enemy_0'));
      if (a.abilityName !== 'Burst') continue;   // a hit emptied the bank first: the turn was lost
      expect(a.command).toMatchObject({ type: 'ability', abilityId: 'burst' });
      expect(m.marks.focusStacks(MNK)).toBe(0);
      expect(a.nextFill?.factor).toBeCloseTo(plain * 1.3);
      expect(m.abilities.turnsLeft(MNK, 'burst')).toBe(3);
      break;
    }
  });
});
