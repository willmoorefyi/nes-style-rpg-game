/**
 * The Remix timeline (docs/REMIX_ATB_CORE_PLAN.md 13.2, acceptance 4 to 6): who it lists and in what order, the names,
 * the row's place, and how often its first prediction beyond the known line comes true.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { RemixBattleMachine } from '../../../../src/battle/remix/RemixBattleMachine.js';
import { TIMELINE_COUNT, TIMELINE_FONT, TIMELINE_NAME, TIMELINE_Y, shortName, timelineOrder } from '../../../../src/scenes/battle/remix/remixTimeline.js';
import { glyphWidth } from '../../../../src/scenes/battle/battleMessageUtils.js';
import { BATTLE_MESSAGE_HEIGHT, STRIP_Y } from '../../../../src/scenes/battle/BattleSceneTypes.js';
import { GAME_WIDTH } from '../../../../src/core/LayoutConstants.js';
import { Inventory } from '../../../../src/entities/Inventory.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../../src/data/remix/remixBattle.js';
import type { RemixEnemyFile } from '../../../../src/types/remix.js';
import type { Opening } from '../../../../src/battle/openingRound.js';
import { SPELLS, enemyCopy } from '../../../helpers/balanceData.js';
import { mulberry32 } from '../../../helpers/battlePolicies.js';
import { atbRules, chooseCommand } from '../../../helpers/remixAtb.js';
import { installRemix, remixParty, type Stage } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const foe = (id: string) => remixEnemy(enemyCopy(id), RemixWorld.rules);
function machine(stage: Stage, enemies: string[], seed: number, opening: Opening = 'normal'): { m: RemixBattleMachine; rng: () => number } {
  const rng = mulberry32(seed);
  const m = new RemixBattleMachine({ party: remixParty('R', stage), enemies: enemies.map(foe), spells: SPELLS, inventory: new Inventory(),
    canRun: false, opening }, atbRules(), rng);
  m.startBattle();
  m.begin();
  return { m, rng };
}

describe('timelineOrder', () => {
  it('the actor on stage is first, the orders in line follow in order, then the ready heroes; eight entries', () => {
    const { m } = machine(2, ['ogre', 'ogre'], 3, 'first');   // first strike: every hero is ready
    expect(m.ready.length).toBe(5);
    m.submit({ type: 'fight', actorId: 'party_2', targetId: m.livingEnemies[0].id });
    m.submit({ type: 'fight', actorId: 'party_4', targetId: m.livingEnemies[0].id });
    m.update(0.01);
    expect(m.stage?.action.actorId).toBe('party_2');
    const order = timelineOrder(m);
    expect(order.slice(0, 5)).toEqual(['party_2', 'party_4', ...m.ready]);
    expect(order.length).toBe(TIMELINE_COUNT);
  });

  it('a fallen hero, a hero turned to stone and a fallen enemy never appear; nor an enemy whose gauge is held', () => {
    const { m } = machine(2, ['ogre', 'ogre'], 3);
    m.allParty[1].currentHp = 0;
    m.allParty[3].statusTracker.apply('stone');
    m.allEnemies[0].currentHp = 0;
    const order = timelineOrder(m, 30);
    for (const id of ['party_1', 'party_3', m.allEnemies[0].id]) expect(order).not.toContain(id);
    expect(order).toContain(m.allEnemies[1].id);
    m.clock.hold(m.allEnemies[1].id, true);
    expect(timelineOrder(m, 30)).not.toContain(m.allEnemies[1].id);
  });

  it('names: seven letters at most, and two of a kind keep their letter', () => {
    expect(shortName('Ogre A')).toBe('Ogre A');
    expect(shortName('Goblin B')).toBe('Gobli B');
    expect(shortName('Hill Gigas')).toBe('Hill Gi');
    expect(shortName('Goblin A')).not.toBe(shortName('Goblin B'));
  });

  it('layout: the row is under the message window and above the windows of the strip; its widest text fits the screen', () => {
    expect(TIMELINE_Y).toBeGreaterThanOrEqual(BATTLE_MESSAGE_HEIGHT);
    expect(TIMELINE_Y + TIMELINE_FONT).toBeLessThan(STRIP_Y);
    const chars = 6 + TIMELINE_COUNT * (TIMELINE_NAME + 1 + 2);
    expect(chars * glyphWidth(TIMELINE_FONT)).toBeLessThan(GAME_WIDTH);
  });
});

describe('the prediction (a reported guardrail)', () => {
  const FILE = parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as RemixEnemyFile;
  const pool = (stage: number): string[] => Object.entries(FILE.enemies).filter(([, r]) => r.stage === stage && !r.boss).map(([id]) => id);

  /** Share of the cases where the first predicted actor beyond the known line (stage, queue, ready) was the next such actor. */
  function accuracy(stage: Stage, seeds: number): { hit: number; n: number } {
    let hit = 0, n = 0;
    for (let s = 1; s <= seeds; s++) {
      const pick = mulberry32(s * 31 + stage), ids = pool(stage);
      const { m, rng } = machine(stage, Array.from({ length: 4 }, () => ids[Math.floor(pick() * ids.length)]), s);
      let pending: { known: Set<string>; guess: string | undefined } | null = null;
      while (!m.isOver && m.clock.time < 600) {
        if (m.livingEnemies.length > 0) for (const id of [...m.ready]) m.submit(chooseCommand(m, id, 'sensible', rng));
        const dt = m.untilNext();
        if (!Number.isFinite(dt)) break;
        const a = m.update(dt);
        if (!a) continue;
        if (pending && !pending.known.has(a.actorId)) { n++; if (pending.guess === a.actorId) hit++; pending = null; }
        else pending?.known.delete(a.actorId);
        if (!pending) {
          const known: Set<string> = new Set([a.actorId, ...m.waitingActions.map((q) => q.id), ...m.ready]);
          pending = { known, guess: timelineOrder(m, 30).find((id) => !known.has(id)) };
        }
      }
    }
    return { hit, n };
  }

  it('the first actor predicted beyond the known line is the next one: G2 98.5 %, G5 93.5 % (guardrail: at least 90 %)', () => {
    for (const stage of [2, 5] as Stage[]) {
      const { hit, n } = accuracy(stage, 40);
      if (process.env.ATB_REPORT) console.log(`timeline G${stage}: ${hit}/${n} = ${(hit / n * 100).toFixed(1)} %`);
      expect(n).toBeGreaterThan(100);
      expect(hit / n).toBeGreaterThanOrEqual(0.9);
    }
  });
});
