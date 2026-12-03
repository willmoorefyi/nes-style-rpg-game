/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi, afterEach } from 'vitest';
import { DebugMenuScene } from '../../../src/scenes/debugMenu/DebugMenuScene.js';
import { DebugScenarioLoader } from '../../../src/systems/DebugScenarioLoader.js';
import type { Game } from '../../../src/core/Game.js';
import { createMockGame } from '../../helpers/testUtils.js';

const SCENARIOS = Array.from({ length: 25 }, (_, i) => ({
  id: `s${i}`, name: `Scenario ${i}`, party: [], items: {}, gold: 0, enemies: ['goblin'],
  ...(i % 2 === 1 ? { mode: 'field' as const, map: 'cornelia', spawn: [1, 1] as [number, number] } : {}),
}));

function menuGame() {
  const game = createMockGame();
  let now: string | undefined;
  game.input.isJustPressed = vi.fn((a: string) => a === now);
  game.scenes.push = vi.fn().mockResolvedValue(undefined);
  game.scenes.pop = vi.fn().mockResolvedValue(undefined);
  Object.assign(game.assets, { loadYaml: vi.fn().mockResolvedValue(SCENARIOS) });
  return { game, press: (a?: string) => { now = a; } };
}

async function open(session = { lastIndex: 0 }) {
  const { game, press } = menuGame();
  const scene = new DebugMenuScene(game as unknown as Game, session);
  await scene.enter();
  const tap = async (...actions: string[]) => {
    for (const a of actions) { press(a); scene.update(1); }
    press(undefined);
    for (let i = 0; i < 3; i++) await new Promise((r) => setTimeout(r, 0));
  };
  return { game, scene, tap, session };
}

describe('DebugMenuScene (QOL debug)', () => {
  afterEach(() => { vi.restoreAllMocks(); });

  it('lists the sandbox first, then the scenarios, with the id and name in the help line', async () => {
    const { scene, tap } = await open();
    expect(scene.rowLabels[0]).toBe('Battle sandbox');
    expect(scene.rowLabels[1]).toBe('BATTLE Scenario 0');
    expect(scene.rowLabels[2]).toBe('FIELD  Scenario 1');
    expect(scene.rowLabels.length).toBe(26);
    await tap('down');
    expect(scene.helpText).toContain('s0 (battle)');
    expect(scene.helpText).toContain('Scenario 0');
  });

  it('up from the first row wraps to the last; left / right page by 10', async () => {
    const { scene, tap } = await open();
    await tap('up');
    expect(scene.selectedIndex).toBe(25);
    await tap('down');
    expect(scene.selectedIndex).toBe(0);
    await tap('right', 'right');
    expect(scene.selectedIndex).toBe(20);
    await tap('right');
    expect(scene.selectedIndex).toBe(25);
    await tap('left');
    expect(scene.selectedIndex).toBe(15);
  });

  it('confirm on the first row pushes debugSandbox and runs no scenario', async () => {
    const run = vi.spyOn(DebugScenarioLoader.prototype, 'run').mockResolvedValue(undefined);
    const { game, tap } = await open();
    await tap('confirm');
    expect(game.scenes.push).toHaveBeenCalledWith('debugSandbox');
    expect(run).not.toHaveBeenCalled();
  });

  it('confirm on a scenario runs it through the loader (field and battle alike) and remembers the row', async () => {
    const run = vi.spyOn(DebugScenarioLoader.prototype, 'run').mockResolvedValue(undefined);
    const { game, scene, tap, session } = await open();
    await tap('down', 'down', 'confirm');
    expect(run).toHaveBeenCalledTimes(1);
    expect(run.mock.calls[0][0].id).toBe('s1');
    expect(game.scenes.push).not.toHaveBeenCalledWith('debugSandbox');
    expect(session.lastIndex).toBe(2);
    await tap('confirm');                       // a second confirm while it starts is ignored
    expect(run).toHaveBeenCalledTimes(1);
    scene.onResume();                           // the battle popped back here
    await tap('up', 'confirm');
    expect(run.mock.calls[1][0].id).toBe('s0');
  });

  it('reopening lands on the last picked row', async () => {
    const { scene } = await open({ lastIndex: 17 });
    expect(scene.selectedIndex).toBe(17);
    const clamped = await open({ lastIndex: 999 });
    expect(clamped.scene.selectedIndex).toBe(25);
  });

  it('cancel pops back to the title', async () => {
    const { game, tap } = await open();
    await tap('cancel');
    expect(game.scenes.pop).toHaveBeenCalledTimes(1);
  });

  it('a scenario that fails to start logs and the menu takes input again', async () => {
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    const run = vi.spyOn(DebugScenarioLoader.prototype, 'run').mockRejectedValue(new Error('no map'));
    const { tap } = await open();
    await tap('down', 'confirm');
    expect(err).toHaveBeenCalled();
    await tap('confirm');
    expect(run).toHaveBeenCalledTimes(2);
  });

  it('a yaml that fails to load logs, and cancel still goes back', async () => {
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    const { game, press } = menuGame();
    (game.assets as unknown as { loadYaml: ReturnType<typeof vi.fn> }).loadYaml.mockRejectedValue(new Error('404'));
    const scene = new DebugMenuScene(game as unknown as Game, { lastIndex: 0 });
    await scene.enter();
    expect(err).toHaveBeenCalled();
    press('cancel');
    scene.update(1);
    expect(game.scenes.pop).toHaveBeenCalledTimes(1);
  });
});
