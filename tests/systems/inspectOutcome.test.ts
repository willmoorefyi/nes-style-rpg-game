/** Pass CS M2 (docs/CLASSIC_SITES_PLAN.md 3.1): levers and toggles on inspect cells. */
import { describe, expect, it } from 'vitest';
import { inspectOutcome } from '../../src/systems/fieldRulesSites.js';
import type { MapInspectCell } from '../../src/types/index.js';

const at = (c: Omit<MapInspectCell, 'x' | 'y'>) => ({ inspect: [{ x: 2, y: 3, ...c }] });
const flags = (...f: string[]) => new Set(f);
const cell = { x: 2, y: 3 };

describe('inspectOutcome (M2)', () => {
  it('a plain cell gives its text and changes nothing; no cell gives null', () => {
    expect(inspectOutcome(at({ text: ['A sign.'] }), cell, flags())).toEqual({ lines: ['A sign.'], setFlags: [], clearFlags: [] });
    expect(inspectOutcome(at({ text: ['A sign.'] }), { x: 0, y: 0 }, flags())).toBeNull();
  });

  it('a once lever sets its flag with its onText, then shows its text and changes nothing', () => {
    const map = at({ text: [{ condition: 'CS01_A', text: ['Down.'] }, { text: ['A lever.'] }], setFlag: 'CS01_A', once: true, onText: ['Clunk.'] });
    expect(inspectOutcome(map, cell, flags())).toEqual({ lines: ['Clunk.'], setFlags: ['CS01_A'], clearFlags: [] });
    expect(inspectOutcome(map, cell, flags('CS01_A'))).toEqual({ lines: ['Down.'], setFlags: [], clearFlags: [] });
  });

  it('a toggle flips its flag both ways', () => {
    const map = at({ text: ['A stone.'], toggleFlag: 'CS02_W', onText: ['Open.'], offText: ['Shut.'] });
    expect(inspectOutcome(map, cell, flags())).toEqual({ lines: ['Open.'], setFlags: ['CS02_W'], clearFlags: [] });
    expect(inspectOutcome(map, cell, flags('CS02_W'))).toEqual({ lines: ['Shut.'], setFlags: [], clearFlags: ['CS02_W'] });
  });

  it('a lever whose requiredFlag is unmet shows blockedText and changes nothing', () => {
    const map = at({ text: ['A lever.'], setFlag: 'CS07_B', requiredFlag: 'CS07_TORCH', blockedText: ['Webs hold it.'] });
    expect(inspectOutcome(map, cell, flags())).toEqual({ lines: ['Webs hold it.'], setFlags: [], clearFlags: [] });
    expect(inspectOutcome(map, cell, flags('CS07_TORCH'))!.setFlags).toEqual(['CS07_B']);
  });

  it('a clearFlag lever clears its flag', () => {
    const map = at({ text: ['A valve.'], clearFlag: 'CS12_SAND' });
    expect(inspectOutcome(map, cell, flags('CS12_SAND'))!.clearFlags).toEqual(['CS12_SAND']);
  });
});
