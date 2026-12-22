/**
 * Abilities step A1 (docs/REMIX_ABILITIES_PLAN.md 3.2, 13): Defend. A defending hero takes half of an enemy's strike
 * and spell until its own next turn takes the stage; its next gauge starts at a quarter; without the rule there is no
 * Defend. Real data, the real machine.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import type { StagedAction } from '../../../src/battle/remix/remixTurn.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import type { RemixBattleRules } from '../../../src/types/remix.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { atbRules } from '../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

interface Hit { target: string; damage: number; defending: boolean; spell: boolean }
/** Every hero defends at every turn; the hits the enemies land, each with whether its target was defending. */
function watch(battle: RemixBattleRules | undefined, seconds = 45, foes = ['ogre', 'ogre_mage', 'ogre']): { hits: Hit[]; actions: StagedAction[]; m: RemixBattleMachine } {
  const party = remixParty('S', 3);
  for (const c of party) c.currentHp = c.maxHp;
  const m = new RemixBattleMachine({ party, enemies: foes.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)), spells: SPELLS, canRun: false },
    atbRules(), mulberry32(77), battle);
  m.startBattle(); m.begin();
  const hits: Hit[] = [], actions: StagedAction[] = [];
  while (!m.isOver && m.clock.time < seconds) {
    for (const id of [...m.ready]) m.submit({ type: 'defend', actorId: id });
    const a = m.update(m.untilNext());
    if (!a) continue;
    actions.push(a);
    if (a.isEnemy) for (const e of a.damageEvents) if (!e.isHeal && e.targetId.startsWith('party_')) {
      hits.push({ target: e.targetId, damage: e.damage, defending: m.marks.isDefending(e.targetId), spell: a.command?.type === 'magic' });
    }
  }
  return { hits, actions, m };
}
const rules = (): RemixBattleRules => RemixWorld.rules!.battle!;

describe('Defend (abilities step A1)', () => {
  for (const [what, foes] of [['a strike', ['ogre', 'ogre']], ['a spell', ['ogre_mage', 'ogre_mage']]] as const) {
    it(`${what} on a defending hero deals half, a hit on a hero not defending is whole (the same seed with the factor at 1)`, () => {
      const on = watch(rules(), 45, [...foes]).hits, off = watch({ ...rules(), defend: { taken: 1, gauge: rules().defend!.gauge } }, 45, [...foes]).hits;
      // the two runs share every roll until a hero falls in the run without the factor: compare up to there
      let n = 0;
      while (n < Math.min(on.length, off.length) && on[n].target === off[n].target && on[n].spell === off[n].spell) n++;
      let halved = 0;
      for (let i = 0; i < n; i++) {
        if (!on[i].defending) { expect(on[i].damage).toBe(off[i].damage); continue; }
        if (on[i].spell === (what === 'a spell')) halved++;
        expect(on[i].damage).toBe(Math.max(1, Math.floor(off[i].damage * 0.5)));
      }
      expect(halved).toBeGreaterThanOrEqual(3);
    });
  }

  it('the mark holds from the Defend to the hero\'s next turn, and a second Defend leaves no gap', () => {
    const { m, actions } = watch(rules(), 12);
    const mine = actions.filter((a) => a.actorId === 'party_0');
    expect(mine.length).toBeGreaterThanOrEqual(2);
    expect(mine.every((a) => a.command?.type === 'defend' && a.messages.some((x) => / defends\.$/.test(x.text)))).toBe(true);
    expect(m.marks.isDefending('party_0')).toBe(true);
    expect(m.marks.tag('party_0')).toBe('DEF');
  });

  it('the mark ends when the hero\'s next turn takes the stage, and when the hero falls', () => {
    const party = remixParty('S', 3);
    const m = new RemixBattleMachine({ party, enemies: [remixEnemy(enemyCopy('ogre'), RemixWorld.rules)], spells: SPELLS, canRun: false }, atbRules(), mulberry32(3));
    m.startBattle(); m.begin();
    let defended = false, fought: StagedAction | null = null;
    while (!m.isOver && m.clock.time < 40 && !fought) {
      for (const id of [...m.ready]) {
        if (id !== 'party_0') m.submit({ type: 'defend', actorId: id });
        else if (!defended) defended = m.submit({ type: 'defend', actorId: id });
        else m.submit({ type: 'fight', actorId: id, targetId: 'enemy_0' });
      }
      const a = m.update(m.untilNext());
      if (a?.actorId === 'party_0' && a.command?.type === 'fight') fought = a;
    }
    expect(fought).not.toBeNull();
    expect(m.marks.isDefending('party_0')).toBe(false);
    expect(m.marks.isDefending('party_1')).toBe(true);
    party[1].currentHp = 0;
    m.update(m.untilNext());
    expect(m.marks.isDefending('party_1')).toBe(false);
  });

  it('the gauge after a Defend starts at a quarter of a fill', () => {
    const party = remixParty('S', 3);
    const m = new RemixBattleMachine({ party, enemies: [remixEnemy(enemyCopy('ogre'), RemixWorld.rules)], spells: SPELLS, canRun: false }, atbRules(), mulberry32(3));
    m.startBattle(); m.begin();
    let seen = -1;
    while (!m.isOver && m.clock.time < 40 && seen < 0) {
      for (const id of [...m.ready]) m.submit({ type: 'defend', actorId: id });
      const before = m.stage?.action;
      m.update(m.untilNext());
      if (before?.command?.type === 'defend' && m.stage?.action !== before) seen = m.clock.gauge(before.actorId);
    }
    expect(seen).toBeGreaterThanOrEqual(25);
    expect(seen).toBeLessThan(30);
  });

  it('without the rule there is no Defend: the command is a lost turn and sets no mark', () => {
    const { defend: _none, ...bare } = rules();
    const { actions, m } = watch(bare, 6);
    expect(m.marks.canDefend).toBe(false);
    expect(actions.some((a) => a.messages.some((x) => x.text === 'Cannot defend.'))).toBe(true);
    expect(m.marks.isDefending('party_0')).toBe(false);
  });
});
