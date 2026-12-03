/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import { InputManager } from '../../src/core/InputManager.js';

// QOL names: the typed-text hook the name grid reads
describe('InputManager: typed keys', () => {
  let input: InputManager;
  beforeEach(() => { input = new InputManager(); input.attach(); });
  afterEach(() => input.detach());

  const down = (key: string, code: string, init: KeyboardEventInit = {}): void => {
    window.dispatchEvent(new KeyboardEvent('keydown', { key, code, ...init }));
  };

  it('records printable keys and Backspace / Enter / Escape in order, case as typed', () => {
    down('a', 'KeyA');
    down('Z', 'KeyZ', { shiftKey: true });
    down('Backspace', 'Backspace');
    down('Enter', 'Enter');
    down('Escape', 'Escape');
    down(' ', 'Space');
    expect(input.typedKeys().map((t) => t.key)).toEqual(['a', 'Z', 'Backspace', 'Enter', 'Escape', ' ']);
  });

  it('leaves out arrows, Shift, Ctrl / Meta / Alt chords and IME composition', () => {
    down('ArrowUp', 'ArrowUp');
    down('Shift', 'ShiftLeft');
    down('c', 'KeyC', { ctrlKey: true });
    down('v', 'KeyV', { metaKey: true });
    down('x', 'KeyX', { altKey: true });
    down('k', 'KeyK', { isComposing: true });
    expect(input.typedKeys()).toEqual([]);
  });

  it('keeps key repeat (a held Backspace deletes on), and update() empties the list', () => {
    down('Backspace', 'Backspace');
    down('Backspace', 'Backspace', { repeat: true });
    expect(input.typedKeys()).toHaveLength(2);
    input.update();
    expect(input.typedKeys()).toEqual([]);
  });

  it('holdOff spends the typed keys, and a mapped key is left out while its action is held', () => {
    down('q', 'KeyQ');
    input.holdOff(2, ['confirm']);
    expect(input.typedKeys()).toEqual([]);
    down('z', 'KeyZ');   // confirm is held off
    down('q', 'KeyQ');   // no action: still typed
    expect(input.typedKeys().map((t) => t.key)).toEqual(['q']);
  });

  it('consumeKey spends the key\'s action for the frame; other keys of the action still count', () => {
    down('z', 'KeyZ');
    expect(input.isJustPressed('confirm')).toBe(true);
    input.consumeKey('KeyZ');
    expect(input.isJustPressed('confirm')).toBe(false);
    expect(input.isPressed('confirm')).toBe(true);
    down('Enter', 'Enter');
    expect(input.isJustPressed('confirm')).toBe(true);
  });

  it('a tap released before the tick is consumed too', () => {
    down('x', 'KeyX');
    window.dispatchEvent(new KeyboardEvent('keyup', { key: 'x', code: 'KeyX' }));
    input.consumeKey('KeyX');
    expect(input.isJustPressed('cancel')).toBe(false);
  });

  it('an event without a key (a stand-in) still drives its action and types nothing', () => {
    window.dispatchEvent(Object.assign(new Event('keydown'), { code: 'KeyZ', repeat: false }));
    expect(input.isJustPressed('confirm')).toBe(true);
    expect(input.typedKeys()).toEqual([]);
  });
});
