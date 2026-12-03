/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi, afterEach } from 'vitest';
import { NameEntryGrid, NAME_GRID_HELP } from '../../src/ui/NameEntryGrid.js';
import { InputManager } from '../../src/core/InputManager.js';
import { visibleLabels } from '../helpers/realData.js';

// QOL names (2026-12-03): with a keyboard the name is typed; the arrows and the grid still work
const CODES: Record<string, string> = { ' ': 'Space', '.': 'Period', '-': 'Minus', Enter: 'Enter', Escape: 'Escape',
  Backspace: 'Backspace', ArrowUp: 'ArrowUp', ArrowDown: 'ArrowDown', ArrowLeft: 'ArrowLeft', ArrowRight: 'ArrowRight' };
const codeOf = (key: string): string =>
  CODES[key] ?? (/^[a-z]$/i.test(key) ? `Key${key.toUpperCase()}` : /^\d$/.test(key) ? `Digit${key}` : 'Unidentified');

let input: InputManager | undefined;
afterEach(() => { input?.detach(); input = undefined; });

function grid(defaultName = 'FGHTR') {
  const onDone = vi.fn();
  const onExit = vi.fn();
  const g = new NameEntryGrid({ defaultName, onDone, onExit });
  const im = new InputManager();
  im.attach();
  input = im;
  /** One frame per key, as the game loop runs it: keydown, the grid's update, keyup, input.update(). */
  const key = (...keys: string[]): void => {
    for (const k of keys) {
      window.dispatchEvent(new KeyboardEvent('keydown', { key: k, code: codeOf(k) }));
      g.update(im);
      window.dispatchEvent(new KeyboardEvent('keyup', { key: k, code: codeOf(k) }));
      im.update();
    }
  };
  const type = (text: string): void => key(...text);
  return { g, onDone, onExit, key, type };
}

describe('QOL names: typing a name', () => {
  it('typed letters replace the default and Enter finishes the name', () => {
    const { g, onDone, type, key } = grid();
    type('Rolf');
    expect(g.value).toBe('Rolf');
    key('Enter');
    expect(onDone).toHaveBeenCalledWith('Rolf');
  });

  it('keeps the case as typed, and digits, ".", "-" and space are allowed', () => {
    const { g, type } = grid('');
    type('b.M-1 ');
    expect(g.value).toBe('b.M-1 ');
  });

  it('ignores characters the grid does not have', () => {
    const { g, type } = grid('');
    type('A!_?é/B');
    expect(g.value).toBe('AB');
  });

  it('caps the name at 6 characters', () => {
    const { g, type } = grid('');
    type('Abcdefgh');
    expect(g.value).toBe('Abcdef');
  });

  it('Z and X type letters: they neither pick the highlighted key nor delete', () => {
    const { g, onDone, onExit, type } = grid();
    type('ZaX');
    expect(g.value).toBe('ZaX');
    type('xz');
    expect(g.value).toBe('ZaXxz');
    expect(onDone).not.toHaveBeenCalled();
    expect(onExit).not.toHaveBeenCalled();
  });

  it('Z typed at the 6-letter cap still does not act as confirm', () => {
    const { g, onDone, type } = grid('');
    type('ABCDEFZ');
    expect(g.value).toBe('ABCDEF');
    expect(onDone).not.toHaveBeenCalled();
  });

  it('Backspace deletes the last letter and stops at an empty name; Escape then leaves the grid', () => {
    const { g, onExit, key } = grid('AB');
    key('Backspace');
    expect(g.value).toBe('A');
    key('Backspace', 'Backspace', 'Backspace');
    expect(g.value).toBe('');
    expect(onExit).not.toHaveBeenCalled();
    key('Escape');
    expect(onExit).toHaveBeenCalledTimes(1);
  });

  it('Escape deletes a letter, as cancel did', () => {
    const { g, key } = grid('AB');
    key('Escape');
    expect(g.value).toBe('A');
  });

  it('Enter on an emptied name gives the default', () => {
    const { onDone, key } = grid('MONK');
    key('Backspace', 'Backspace', 'Backspace', 'Backspace', 'Enter');
    expect(onDone).toHaveBeenCalledWith('MONK');
  });

  it('a typed character moves the grid cursor to its key', () => {
    const { g, type } = grid('');
    type('q');
    expect(g.cursorCell).toBe('q');
    type(' ');
    expect(g.cursorCell).toBe(' ');
  });

  it('after an arrow move, Enter and Space pick the highlighted key; typing again makes Enter finish', () => {
    const { g, onDone, key, type } = grid('');
    key('ArrowUp');                  // End -> '3'
    expect(g.cursorCell).toBe('3');
    key('Enter');
    key(' ');
    expect(g.value).toBe('33');
    expect(onDone).not.toHaveBeenCalled();
    type('a');
    key('Enter');
    expect(onDone).toHaveBeenCalledWith('33a');
  });

  it('the arrow path reaches End and picks it with Enter', () => {
    const { onDone, key, type } = grid('');
    type('Al');                      // cursor on 'l'
    key('ArrowDown', 'ArrowDown');   // 'l' -> 'y' -> '-'
    key('ArrowDown');                // -> End
    key('Enter');
    expect(onDone).toHaveBeenCalledWith('Al');
  });

  it('the help line names both ways', () => {
    const { g } = grid();
    expect(NAME_GRID_HELP).toBe('Type a name, Enter when done.   Arrows + Space: pick a key.');
    expect(visibleLabels(g)).toContain(NAME_GRID_HELP);
  });
});
