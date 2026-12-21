/** Pass RP (docs/REMIX_PLACEMENT_PLAN.md 2): the mode select: two choices, the choice is the next New Game's mode. */
import { afterEach, describe, expect, it, vi } from 'vitest';
import { MODE_CHOICES, ModeSelectScene } from '../../src/scenes/ModeSelectScene.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { Game } from '../../src/core/Game.js';
import { createMockGame } from '../helpers/testUtils.js';

function modeGame() {
  const game = { ...createMockGame(), nextGameMode: null as string | null };
  let pressed: string | null = null;
  game.input.isJustPressed.mockImplementation((a: string) => a === pressed);
  return { game, press: (a: string | null) => { pressed = a; } };
}
const available = (on: boolean) => vi.spyOn(RemixWorld, 'available', 'get').mockReturnValue(on);

afterEach(() => { vi.restoreAllMocks(); });

describe('ModeSelectScene', () => {
  it('offers Classic and Remix, two lines each', () => {
    expect(MODE_CHOICES.map((c) => c.mode)).toEqual(['classic', 'remix']);
    for (const c of MODE_CHOICES) expect(c.lines).toHaveLength(2);
  });

  it('confirm on the first row starts a Classic party creation, once', () => {
    available(true);
    const { game, press } = modeGame();
    const scene = new ModeSelectScene(game as unknown as Game);
    scene.enter();
    press('confirm');
    scene.update(1);
    scene.update(1);
    expect(game.nextGameMode).toBe('classic');
    expect(game.scenes.switchTo).toHaveBeenCalledTimes(1);
    expect(game.scenes.switchTo).toHaveBeenCalledWith('partyCreation');
  });

  it('down then confirm starts Remix; cancel goes back to the title and sets nothing', () => {
    available(true);
    const a = modeGame();
    const scene = new ModeSelectScene(a.game as unknown as Game);
    scene.enter();
    a.press('down');
    scene.update(1);
    a.press('confirm');
    scene.update(1);
    expect(a.game.nextGameMode).toBe('remix');
    expect(a.game.scenes.switchTo).toHaveBeenCalledWith('partyCreation');

    const b = modeGame();
    const back = new ModeSelectScene(b.game as unknown as Game);
    back.enter();
    b.press('cancel');
    back.update(1);
    expect(b.game.nextGameMode).toBeNull();
    expect(b.game.scenes.switchTo).toHaveBeenCalledWith('title');
  });

  it('Remix cannot be chosen when its files did not load', () => {
    available(false);
    const { game, press } = modeGame();
    const scene = new ModeSelectScene(game as unknown as Game);
    scene.enter();
    press('down');
    scene.update(1);
    press('confirm');
    scene.update(1);
    expect(game.nextGameMode).not.toBe('remix');
  });
});
