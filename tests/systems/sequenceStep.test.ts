/** Pass CS M3 (docs/CLASSIC_SITES_PLAN.md 3.1): step plates and ordered stones. */
import { describe, expect, it } from 'vitest';
import { sequenceStep } from '../../src/systems/fieldRulesSites.js';
import type { MapSequence } from '../../src/types/index.js';

const plate: MapSequence = { id: 'p', cells: [[4, 13]], flag: 'CS01_PLATE', text: ['Click.'] };
const stones: MapSequence = { id: 's', cells: [[1, 1], [2, 1], [3, 1]], flag: 'CS06_STONES' };
const none = new Set<string>();

describe('sequenceStep (M3)', () => {
  it('a plate (one cell) sets its flag and its lines at once', () => {
    const r = sequenceStep({ sequences: [plate] }, new Map(), { x: 4, y: 13 }, none);
    expect(r.setFlags).toEqual(['CS01_PLATE']);
    expect(r.lines).toEqual(['Click.']);
  });

  it('ordered stones: in order they set the flag, a wrong one resets the progress', () => {
    let p = new Map<string, number>();
    for (const x of [1, 2]) p = sequenceStep({ sequences: [stones] }, p, { x, y: 1 }, none).progress;
    expect(p.get('s')).toBe(2);
    const wrong = sequenceStep({ sequences: [stones] }, p, { x: 1, y: 1 }, none);
    expect(wrong.progress.get('s')).toBe(1);                  // the first stone starts it again
    const off = sequenceStep({ sequences: [stones] }, p, { x: 2, y: 1 }, none);
    expect(off.progress.get('s')).toBe(0);
    const done = sequenceStep({ sequences: [stones] }, p, { x: 3, y: 1 }, none);
    expect(done.setFlags).toEqual(['CS06_STONES']);
  });

  it('a solved sequence and a cell outside every sequence change nothing', () => {
    expect(sequenceStep({ sequences: [plate] }, new Map(), { x: 4, y: 13 }, new Set(['CS01_PLATE'])).setFlags).toEqual([]);
    expect(sequenceStep({ sequences: [stones] }, new Map(), { x: 9, y: 9 }, none).progress.size).toBe(0);
  });
});
