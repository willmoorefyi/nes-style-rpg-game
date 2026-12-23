/**
 * REMIX_ATB_CORE_PLAN B1b: in Remix a battle opens on the ATB scene (`RemixBattleScene`), a boss with a form chain
 * (the Chaos fight) too since step B6; in Classic every battle is the classic scene.
 */
import { describe, it, expect, vi, beforeAll, beforeEach, afterAll } from 'vitest';
import { BattleTrigger } from '../../src/systems/BattleTrigger.js';
import { EventBus } from '../../src/core/EventBus.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import type { Game } from '../../src/core/Game.js';
import { createMockGame, testEnemy } from '../helpers/testUtils.js';
import { installRemix } from '../helpers/remixKits.js';

const made = vi.hoisted(() => [] as string[]);
const configs = vi.hoisted(() => [] as { opening?: string; formation?: string; canRun?: boolean; forms?: { id: string }[] }[]);
vi.mock('../../src/scenes/BattleScene.js', () => ({ BattleScene: class { constructor() { made.push('classic'); } } }));
vi.mock('../../src/scenes/battle/remix/RemixBattleScene.js', () => ({ RemixBattleScene: class { constructor(_deps: unknown, config: { opening?: string; formation?: string }) { made.push('remix'); configs.push(config); } } }));

const ROOT = testEnemy({ id: 'chaos', bossPhases: [{ hpThreshold: 0.7, patternId: 'p', form: 'chaos_orrery' }] });
const F2 = testEnemy({ id: 'chaos_orrery', formOf: 'chaos' });

function setup(openingRng?: () => number) {
  const base = createMockGame();
  const game = { ...base, currentMapId: 'overworld', events: new EventBus(),
    party: { ...base.party, all: [{ name: 'Hero', currentHp: 100, maxHp: 100, stats: { agility: 5, luck: 5 } }], toJSON: () => [] } };
  game.data.loadEnemies.mockResolvedValue([ROOT, F2, testEnemy()]);
  return new BattleTrigger(game as unknown as Game, { ensure: async () => {} }, Math.random, openingRng);
}

describe('BattleTrigger and the Remix ATB scene', () => {
  beforeAll(installRemix);
  afterAll(() => { RemixWorld.apply('classic'); });
  beforeEach(() => { made.length = 0; configs.length = 0; });

  it('Remix: a plain battle opens the ATB scene, and so does a form chain (step B6), with its forms and no Run', async () => {
    const trigger = setup();
    await trigger.triggerBattle(['goblin']);
    await trigger.triggerBattle(['chaos']);
    expect(made).toEqual(['remix', 'remix']);
    expect(configs[1].forms?.map((f) => f.id)).toEqual(['chaos_orrery']);
    expect(configs[1].canRun).toBe(false);
  });

  it('step B4: a random battle\'s ambush is a Back Attack or Surrounded, drawn after the opening; a set battle has no formation', async () => {
    const draws = (...values: number[]) => () => values.shift() ?? 0.5;
    await setup(draws(0, 0.9)).triggerBattle(['goblin'], undefined, undefined, undefined, undefined, { random: true });
    await setup(draws(0, 0.1)).triggerBattle(['goblin'], undefined, undefined, undefined, undefined, { random: true });
    await setup(draws(0.5)).triggerBattle(['goblin'], undefined, undefined, undefined, undefined, { random: true });
    await setup(draws(0, 0)).triggerBattle(['goblin']);
    expect(configs.map((c) => [c.opening, c.formation])).toEqual([['surprised', 'back'], ['surprised', 'surrounded'], ['normal', undefined], ['normal', undefined]]);
  });

  it('Classic: every battle opens the classic scene', async () => {
    RemixWorld.apply('classic');
    const trigger = setup();
    await trigger.triggerBattle(['goblin']);
    await trigger.triggerBattle(['chaos']);
    expect(made).toEqual(['classic', 'classic']);
    RemixWorld.apply('remix');
  });
});
