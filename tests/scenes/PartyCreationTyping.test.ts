/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, beforeAll, afterEach, vi } from 'vitest';
import { PartyCreationScene } from '../../src/scenes/PartyCreationScene.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { InputManager } from '../../src/core/InputManager.js';
import type { Character } from '../../src/entities/Character.js';
import type { Game } from '../../src/core/Game.js';
import { loadRealRegistries, visibleLabels } from '../helpers/realData.js';

beforeAll(loadRealRegistries);
// Begin Adventure starts the opening fade; it never needs to finish here
vi.stubGlobal('requestAnimationFrame', () => 0);

// QOL names (2026-12-03): the whole new-game flow with names typed on a real keyboard (InputManager on window)
const CODES: Record<string, string> = { ' ': 'Space', Enter: 'Enter', Escape: 'Escape', Backspace: 'Backspace',
  ArrowUp: 'ArrowUp', ArrowDown: 'ArrowDown' };
const codeOf = (k: string): string => CODES[k] ?? (/^[a-z]$/i.test(k) ? `Key${k.toUpperCase()}` : `Digit${k}`);

let input: InputManager | undefined;
afterEach(() => { input?.detach(); input = undefined; });

function setup() {
  const im = new InputManager();
  im.attach();
  input = im;
  const added: Character[] = [];
  const game = {
    input: im,
    events: { on: vi.fn(), off: vi.fn(), emit: vi.fn() },
    scenes: { switchTo: vi.fn() },
    resetState: vi.fn(),
    gameFlags: new GameFlags(),
    party: { add: (c: Character) => { added.push(c); return true; }, addGold: vi.fn(), get all() { return added; } },
  };
  const scene = new PartyCreationScene(game as unknown as Game);
  scene.enter();
  /** One game frame per key: keydown, the scene's update, keyup, then input.update() as Game's loop does. */
  const key = (...keys: string[]): void => {
    for (const k of keys) {
      window.dispatchEvent(new KeyboardEvent('keydown', { key: k, code: codeOf(k) }));
      scene.update(1);
      window.dispatchEvent(new KeyboardEvent('keyup', { key: k, code: codeOf(k) }));
      im.update();
    }
  };
  return { scene, key, added, game };
}

describe('QOL names: a new party named by typing', () => {
  it('four typed names, one with Z and X, make the party; Z picks a class but types on the grid', () => {
    const { scene, key, added } = setup();
    key('z');                        // class menu: Z confirms (Warrior)
    key(...'ROLF', 'Enter');
    expect(visibleLabels(scene.container)).toContain('1:ROLF WAR');
    key('Enter');                    // Warrior again, with Enter
    key(...'Zax', 'Enter');          // Z and X type letters here
    key('ArrowDown', 'z');           // Thief
    key(...'Mia', 'Enter');
    key('Enter');
    key(...'XZ-9', 'Enter');
    expect(visibleLabels(scene.container).some((l) => l.startsWith('Zax  Warrior'))).toBe(true);
    key('Enter');                    // Begin Adventure
    expect(added.map((c) => c.name)).toEqual(['ROLF', 'Zax', 'Mia', 'XZ-9']);
  });

  it('the slot strip follows the typing, Backspace corrects it, and Escape on an empty name goes back to the class menu', () => {
    const { scene, key } = setup();
    key('Enter');                    // Warrior
    key(...'Bob');
    expect(visibleLabels(scene.container)).toContain('1:Bob WAR');
    key('Backspace');
    expect(visibleLabels(scene.container)).toContain('1:Bo WAR');
    key('Backspace', 'Backspace', 'Escape');
    expect(scene.classIndex).toBe(0);
  });

  it('a held Backspace (key repeat) stops at an empty name and stays on the grid', () => {
    const { scene, key } = setup();
    key('Enter');
    for (let i = 0; i < 6; i++) {
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Backspace', code: 'Backspace', repeat: i > 0 }));
      scene.update(1);
      input?.update();
    }
    expect(scene.classIndex).toBe(-1);
    expect(visibleLabels(scene.container)).toContain('1:---- WAR');
  });
});
