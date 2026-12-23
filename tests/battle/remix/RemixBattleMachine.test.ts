/**
 * The Remix battle machine (docs/REMIX_ATB_CORE_PLAN.md 1.2, 1.3, 2; acceptance B1a.2 and B1a.7): the ready list and
 * the action queue, the turn boundary, held items, the openings on gauges, FAST and SLOW on the clock, and what stops
 * battle time. Real data: the reference parties and the real enemies.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import type { StagedAction } from '../../../src/battle/remix/remixTurn.js';
import type { Opening } from '../../../src/battle/openingRound.js';
import type { Character } from '../../../src/entities/Character.js';
import { Inventory } from '../../../src/entities/Inventory.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { atbRules, runAtbBattle } from '../../helpers/remixAtb.js';
import { installRemix, remixParty, type Stage } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

interface Setup { m: RemixBattleMachine; party: Character[]; inventory: Inventory }
function battle(enemies: string[], opening: Opening, o: { stage?: Stage; rng?: () => number; potions?: number; canRun?: boolean } = {}): Setup {
  const party = remixParty('R', o.stage ?? 2);
  const inventory = new Inventory();
  if (o.potions) inventory.add('potion', o.potions);
  const m = new RemixBattleMachine({ party, enemies: enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)), spells: SPELLS,
    inventory, opening, canRun: o.canRun ?? false }, atbRules(), o.rng ?? mulberry32(7));
  early = null;
  m.startBattle();
  m.begin();
  return { m, party, inventory };
}
/** The action that took the stage in the same step that ended the one before (kept by `finish` for `next`). */
let early: StagedAction | null = null;
/** Step until an action takes the stage (or `seconds` pass); returns it. */
function next(m: RemixBattleMachine, seconds = 60): StagedAction | null {
  if (early) { const a = early; early = null; return a; }
  for (const end = m.clock.time + seconds; m.clock.time < end && !m.isOver;) {
    const a = m.update(m.untilNext());
    if (a) return a;
  }
  return null;
}
/** Step until the action on stage has ended (the next one may take the stage in the same step). */
function finish(m: RemixBattleMachine): void {
  const on = m.stage?.action;
  while (on && m.stage?.action === on && !m.isOver) early = m.update(m.stage.left);
}
const fight = (actorId: string, targetId = 'enemy_0') => ({ type: 'fight' as const, actorId, targetId });

describe('the ready list and the action queue', () => {
  it('a hero with a waiting action is not ready; its gauge stays full until its action ends, then starts from 0', () => {
    const { m } = battle(['garland'], 'first');
    expect(m.ready).toEqual(['party_0', 'party_1', 'party_2', 'party_3', 'party_4']);
    expect(m.submit(fight('party_2'))).toBe(true);
    expect(m.ready).not.toContain('party_2');
    expect(m.waitingActions.map((q) => q.id)).toEqual(['party_2']);
    expect(m.submit(fight('party_2'))).toBe(false);
    const a = next(m);
    expect(a?.actorId).toBe('party_2');
    expect(m.clock.isFull('party_2')).toBe(true);
    finish(m);
    expect(m.clock.gauge('party_2')).toBe(0);
    expect(m.ready).not.toContain('party_2');
  });

  it('one action at a time: the queue keeps its order while the stage is busy', () => {
    const { m } = battle(['garland'], 'first');
    for (const id of ['party_3', 'party_0', 'party_4']) m.submit(fight(id));
    const order: string[] = [];
    for (let i = 0; i < 3; i++) {
      const a = next(m);
      expect(m.stage?.action).toBe(a);
      order.push(a!.actorId);
      finish(m);
    }
    expect(order).toEqual(['party_3', 'party_0', 'party_4']);
  });

  it('gauges that fill during an action join the queue in the order they filled, not in id order (step B1c)', () => {
    const { m } = battle(['ogre', 'ogre'], 'first');
    m.submit({ type: 'fight', actorId: 'party_0', targetId: m.livingEnemies[0].id });
    expect(m.update(0.001)?.actorId).toBe('party_0');
    const [first, second] = m.allEnemies.map((e) => e.id);
    for (const id of [first, second]) m.clock.hold(id, false);
    m.clock.set(first, 0.9);
    m.clock.set(second, 0.99);
    while (m.stage?.action.actorId === 'party_0' && m.waitingActions.length < 2) m.update(1 / 60);
    expect(m.stage?.action.actorId).toBe('party_0');   // both filled while the hero's action was still on stage
    expect(m.waitingActions.map((q) => q.id)).toEqual([second, first]);
  });

  it('an enemy chooses at its turn boundary: with its likely targets down while it waited, it aims at the one left', () => {
    const { m, party } = battle(['garland'], 'surprised');
    expect(m.ready).toEqual([]);
    expect(m.waitingActions).toEqual([{ id: 'enemy_0', isEnemy: true }]);
    for (const c of party.slice(0, 4)) c.currentHp = 0;
    const a = next(m);
    expect(a?.actorId).toBe('enemy_0');
    expect(a?.command?.targetId).toBe('party_4');
  });

  it('a hero whose target fell while the command waited is re-aimed at a living enemy', () => {
    const { m } = battle(['goblin', 'goblin'], 'first');
    m.submit(fight('party_0', 'enemy_0'));
    m.allEnemies[0].currentHp = 0;
    expect(next(m)?.command?.targetId).toBe('enemy_1');
  });

  it('a hero put to sleep while the command waits loses the turn, and the item it held is free again', () => {
    const { m, party, inventory } = battle(['garland'], 'first', { potions: 1 });
    expect(m.submit({ type: 'item', actorId: 'party_1', targetId: 'party_0', itemId: 'potion' })).toBe(true);
    expect(m.freeItems('potion')).toBe(0);
    party[1].statusTracker.apply('sleep');
    const a = next(m);
    expect(a).toMatchObject({ actorId: 'party_1', kind: 'lost', command: null });
    expect(a?.messages.map((x) => x.text)).toContain(`${party[1].name} is asleep!`);
    expect([m.freeItems('potion'), inventory.getQuantity('potion')]).toEqual([1, 1]);
  });

  it('a hero who falls while the command waits: the action is dropped and its item released', () => {
    const { m, party } = battle(['garland'], 'first', { potions: 1 });
    m.submit({ type: 'item', actorId: 'party_1', targetId: 'party_0', itemId: 'potion' });
    m.submit(fight('party_0'));
    party[1].currentHp = 0;
    expect(next(m)?.actorId).toBe('party_0');
    expect(m.waitingActions).toEqual([]);
    expect(m.freeItems('potion')).toBe(1);
    expect(m.clock.gauge('party_1')).toBe(0);
  });

  it('a held unit cannot be picked twice; the used unit leaves the inventory', () => {
    const { m, party, inventory } = battle(['garland'], 'first', { potions: 1 });
    party[0].currentHp = 1;
    expect(m.submit({ type: 'item', actorId: 'party_1', targetId: 'party_0', itemId: 'potion' })).toBe(true);
    expect(m.submit({ type: 'item', actorId: 'party_2', targetId: 'party_0', itemId: 'potion' })).toBe(false);
    expect(m.ready).toContain('party_2');
    expect(next(m)).toMatchObject({ actorId: 'party_1', kind: 'single' });
    expect(inventory.getQuantity('potion')).toBe(0);
    expect(party[0].currentHp).toBeGreaterThan(1);
  });

  it('a helpless hero whose gauge is full gets a lost-turn entry, not a menu; cured before its turn, the hero is ready', () => {
    const party = remixParty('R', 2);
    party[1].statusTracker.apply('sleep');
    const m = new RemixBattleMachine({ party, enemies: [remixEnemy(enemyCopy('garland'), RemixWorld.rules)], spells: SPELLS, opening: 'first' },
      atbRules(), mulberry32(7));
    m.begin();
    expect(m.ready).not.toContain('party_1');
    expect(m.waitingActions).toEqual([{ id: 'party_1', isEnemy: false }]);
    party[1].statusTracker.remove('sleep');
    expect(m.update(0.01)).toBeNull();
    expect(m.ready[m.ready.length - 1]).toBe('party_1');
    expect(m.waitingActions).toEqual([]);
  });

  it('a ready hero put to sleep loses the menu; cancel at the root sends a hero to the end of the ready list', () => {
    const { m, party } = battle(['garland'], 'first');
    m.defer('party_0');
    expect(m.ready).toEqual(['party_1', 'party_2', 'party_3', 'party_4', 'party_0']);
    party[2].statusTracker.apply('sleep');
    m.submit(fight('party_1'));
    next(m);
    expect(m.ready).not.toContain('party_2');
    expect(m.waitingActions.map((q) => q.id)).toContain('party_2');
  });

  it('the end clears the lists: a won battle has no ready hero and no waiting action, and pays out', () => {
    const r = runAtbBattle(remixParty('R', 2), [remixEnemy(enemyCopy('goblin'), RemixWorld.rules)], SPELLS, 'sensible', mulberry32(3));
    expect(r.outcome).toBe('victory');
    expect([r.machine.ready.length, r.machine.waitingActions.length, r.machine.stage]).toEqual([0, 0, null]);
    expect(r.machine.battleResult).toMatchObject({ victory: true });
    expect(r.machine.battleResult!.xpReward).toBeGreaterThan(0);
    expect(r.machine.currentMessages[0].text).toMatch(/^Victory! \d+ XP each, \d+ Gold\.$/);
  });

  it('the same seed plays the same battle (determinism)', () => {
    const run = (): string[] => runAtbBattle(remixParty('R', 3), ['ogre', 'ogre', 'cobra'].map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)),
      SPELLS, 'sensible', mulberry32(11), { potions: 3 }).log;
    expect(run()).toEqual(run());
  });
});

describe('openings on gauges', () => {
  it('normal: every gauge starts at a random 0 to 40 % of a fill', () => {
    const { m } = battle(['goblin', 'goblin', 'goblin'], 'normal');
    const all = ['party_0', 'party_1', 'party_2', 'party_3', 'party_4', 'enemy_0', 'enemy_1', 'enemy_2'].map((id) => m.clock.gauge(id));
    expect(Math.max(...all)).toBeLessThanOrEqual(40);
    expect(new Set(all).size).toBeGreaterThan(4);
    expect(m.ready).toEqual([]);
  });

  it('surprised: the enemies are full and act first; the heroes start from empty', () => {
    const { m } = battle(['goblin', 'goblin'], 'surprised');
    expect(['party_0', 'party_4'].map((id) => m.clock.gauge(id))).toEqual([0, 0]);
    expect(next(m)?.isEnemy).toBe(true);
  });

  it('first strike: the enemies wait at empty until every living hero has started an action, then fill', () => {
    const { m } = battle(['goblin', 'goblin'], 'first');
    const ids = ['party_0', 'party_1', 'party_2', 'party_3', 'party_4'];
    m.allEnemies.forEach((e) => { e.currentHp = 9999; });
    for (const id of ids.slice(0, 4)) {
      m.submit(fight(id));
      next(m);
      finish(m);
    }
    expect(m.firstStrikeOpen).toBe(true);
    expect(m.clock.gauge('enemy_0')).toBe(0);
    m.submit(fight('party_4'));
    next(m);
    expect(m.firstStrikeOpen).toBe(false);
    finish(m);
    expect(m.clock.gauge('enemy_0')).toBeGreaterThan(0);
  });

  it('first strike: Run cannot fail inside the window (the roll alone would fail here)', () => {
    const { m } = battle(['goblin', 'goblin'], 'first', { rng: () => 0.999, canRun: true });
    m.submit({ type: 'run', actorId: 'party_0' });
    expect(next(m)).toMatchObject({ kind: 'run' });
    finish(m);
    expect(m.outcome).toBe('escaped');
  });

  it('Run outside a first strike rolls the classic chance; a battle that cannot be run from never lets go', () => {
    const failed = battle(['goblin', 'goblin'], 'normal', { rng: () => 0.999, canRun: true });
    failed.m.clock.set('party_0', 1);
    failed.m.update(0.001);
    failed.m.submit({ type: 'run', actorId: 'party_0' });
    expect(next(failed.m)?.messages[0].text).toBe('Cannot escape!');
    const boss = battle(['garland'], 'first');
    boss.m.submit({ type: 'run', actorId: 'party_0' });
    expect(next(boss.m)?.messages[0].text).toBe('Cannot escape!');
    finish(boss.m);
    expect(boss.m.isOver).toBe(false);
  });
});

describe('FAST and SLOW in Remix act on the clock', () => {
  it('FAST gives Haste (the gauge fills 1.5 times as fast), spends the charge and adds no hit multiplier', () => {
    const { m, party } = battle(['garland'], 'first', { stage: 5 });
    const mage = party[4];
    mage.learnSpell('fast', 4);
    mage.restoreAllCharges();
    const before = m.clock.fillSeconds('party_0');
    m.submit({ type: 'magic', actorId: 'party_4', targetId: 'party_0', spellId: 'fast' });
    const a = next(m);
    expect(a?.kind).toBe('single');
    expect(a?.messages.map((x) => x.text)).toEqual([`${mage.name} casts FAST!`, `${party[0].name} is hasted!`]);
    expect(m.clock.speedOf('party_0')).toBe('haste');
    expect(m.clock.fillSeconds('party_0')).toBeCloseTo(before / 1.5, 6);
    expect(party[0].getBuffAmount('hitMult')).toBe(0);
  });

  it('SLOW rolls against the target as a status spell does, then slows its gauge; a silenced caster fizzles as a lost turn', () => {
    const { m, party } = battle(['garland'], 'first', { stage: 5, rng: () => 0 });
    const mage = party[4];
    mage.learnSpell('slow', 2);
    mage.restoreAllCharges();
    m.submit({ type: 'magic', actorId: 'party_4', targetId: 'enemy_0', spellId: 'slow' });
    expect(next(m)?.messages.map((x) => x.text)).toEqual([`${mage.name} casts SLOW!`, 'Garland is slowed!']);
    expect(m.clock.speedOf('enemy_0')).toBe('slow');
    expect(m.allEnemies[0].buffs.get('hitMult')).toBeUndefined();
    finish(m);
    mage.statusTracker.apply('silence');
    m.clock.set('party_4', 1);
    m.update(0.001);
    m.submit({ type: 'magic', actorId: 'party_4', targetId: 'enemy_0', spellId: 'slow' });
    let a = next(m);
    while (a && a.actorId !== 'party_4') { finish(m); a = next(m); }
    expect(a).toMatchObject({ kind: 'lost' });
    expect(a?.messages[0].text).toBe(`${mage.name} is silenced!`);
  });
});

describe('when battle time stops', () => {
  it('a list or a cursor: the gauges and the next start wait; the action on stage finishes', () => {
    const { m } = battle(['garland'], 'first');
    m.submit(fight('party_0'));
    m.submit(fight('party_1'));
    next(m);
    finish(m);
    expect(next(m)?.actorId).toBe('party_1');
    const gauge = m.clock.gauge('party_0'), time = m.clock.time;
    m.listOpen = true;
    for (let i = 0; i < 300 && m.stage; i++) expect(m.update(1 / 60)).toBeNull();
    expect(m.stage).toBeNull();
    expect([m.clock.gauge('party_0'), m.clock.time]).toEqual([gauge, time]);
    m.submit(fight('party_2'));
    expect(m.update(1 / 60)).toBeNull();
    m.listOpen = false;
    expect(m.update(1 / 60)?.actorId).toBe('party_2');
  });

  it('Pause stops everything; the root menu stops nothing (enemies act while a hero is ready)', () => {
    const { m } = battle(['goblin', 'goblin'], 'surprised');
    m.paused = true;
    expect(m.update(5)).toBeNull();
    expect(m.clock.time).toBe(0);
    m.paused = false;
    let enemyActions = 0;
    for (let i = 0; i < 4000 && enemyActions < 3 && !m.isOver; i++) if (m.update(1 / 60)?.isEnemy) enemyActions++;
    expect(m.ready.length).toBeGreaterThan(0);
    expect(enemyActions).toBe(3);
  });
});
