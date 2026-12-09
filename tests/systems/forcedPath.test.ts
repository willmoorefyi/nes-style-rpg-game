/**
 * CS-3-M (docs/CLASSIC_SITES_PLAN.md 3.1 M5, index Q3): the rail lines and the wardens' blinks, pure
 * (`fieldRulesRails.ts`), and their validators (`schemaValidationRails.ts`). RED fixtures: two lines on one cell in
 * the wrong order (the flagged one could never run), a line that ends on another's start, a gap in a path.
 */
import { describe, expect, it } from 'vitest';
import { blinkFlags, blinkState, linesAt, rideAt, rideCells } from '../../src/systems/fieldRulesRails.js';
import { validateRailFields } from '../../src/core/schemaValidationRails.js';
import type { MapBlink, MapConveyor, MapData } from '../../src/types/index.js';

const line = (id: string, path: [number, number][], extra: Partial<MapConveyor> = {}): MapConveyor => ({ id, path, ...extra });
const points: Pick<MapData, 'conveyors' | 'transitions'> = {
  transitions: [{ x: 6, y: 1, targetMap: 'ert-b2', targetEntrance: 'foot' }],
  conveyors: [line('left', [[2, 2], [1, 2], [0, 2]], { requiredFlag: 'CS99_POINTS' }),
    line('right', [[2, 2], [3, 2], [4, 2]]), line('incline', [[4, 1], [5, 1], [6, 1], [7, 1]])],
};

describe('M5: rail rides', () => {
  it('a shared boarding cell takes the first line whose flag holds (the points)', () => {
    expect(rideAt(points, { x: 2, y: 2 }, new Set())?.line.id).toBe('right');
    expect(rideAt(points, { x: 2, y: 2 }, new Set(['CS99_POINTS']))?.line.id).toBe('left');
    expect(rideAt(points, { x: 2, y: 2 }, new Set(['CS99_POINTS']))?.cells).toEqual([{ x: 1, y: 2 }, { x: 0, y: 2 }]);
    expect(linesAt(points, { x: 2, y: 2 }).map((l) => l.id)).toEqual(['left', 'right']);
  });

  it('a step onto a cell that starts no line is no ride', () => {
    expect(rideAt(points, { x: 3, y: 2 }, new Set())).toBeNull();
  });

  it('a transition on the path ends the ride there (the incline)', () => {
    const r = rideAt(points, { x: 4, y: 1 }, new Set());
    expect(r?.cells).toEqual([{ x: 5, y: 1 }, { x: 6, y: 1 }]);
    expect(r?.transition?.targetMap).toBe('ert-b2');
  });

  it('every line cell but its last rolls no random battle (one roll at the ride\'s end)', () => {
    const c = rideCells(points);
    expect(c.has('2,2') && c.has('1,2') && c.has('5,1')).toBe(true);
    expect(c.has('0,2') || c.has('4,2') || c.has('7,1')).toBe(false);
  });

  it('the validator takes the points in the right order', () => {
    expect(() => validateRailFields({ conveyors: points.conveyors }, 8, 4)).not.toThrow();
  });

  it('RED: two lines on one cell in the wrong order', () => {
    const wrong = [line('right', [[2, 2], [3, 2]]), line('left', [[2, 2], [1, 2]], { requiredFlag: 'CS99_POINTS' })];
    expect(() => validateRailFields({ conveyors: wrong }, 8, 4)).toThrow(/never taken/);
  });

  it('RED: a line ending on another line\'s start, a gap in a path, a path off the map', () => {
    expect(() => validateRailFields({ conveyors: [line('a', [[0, 0], [1, 0]]), line('b', [[1, 0], [2, 0]])] }, 8, 4)).toThrow(/end is a line's start/);
    expect(() => validateRailFields({ conveyors: [line('a', [[0, 0], [2, 0]])] }, 8, 4)).toThrow(/4-neighbour/);
    expect(() => validateRailFields({ conveyors: [line('a', [[0, 0], [0, -1]])] }, 8, 4)).toThrow(/off the map/);
    expect(() => validateRailFields({ conveyors: [line('a', [[0, 0]])] }, 8, 4)).toThrow(/two cells/);
  });
});

describe('the wardens\' blinks (real time)', () => {
  const b: MapBlink = { flag: 'CS99_GAZE', eyesFlag: 'CS99_EYES', openMs: 2000, shutMs: 2500, warnMs: 500, phaseMs: 0 };

  it('shut for 2.5 s with a flicker in its last 0.5 s, then open for 2 s', () => {
    expect(blinkState(b, 0)).toEqual({ open: false, eyes: false });
    expect(blinkState(b, 1999)).toEqual({ open: false, eyes: false });
    expect(blinkState(b, 2050)).toEqual({ open: false, eyes: true });     // the flicker's first beat
    expect(blinkState(b, 2200)).toEqual({ open: false, eyes: false });
    expect(blinkState(b, 2300)).toEqual({ open: false, eyes: true });     // its second beat
    expect(blinkState(b, 2500)).toEqual({ open: true, eyes: true });
    expect(blinkState(b, 4499)).toEqual({ open: true, eyes: true });
    expect(blinkState(b, 4500)).toEqual({ open: false, eyes: false });    // the next period
  });

  it('each warden runs at its own phase', () => {
    const late = { ...b, flag: 'CS99_GAZE_2', eyesFlag: 'CS99_EYES_2', phaseMs: 2500 };
    expect([...blinkFlags({ blinks: [b, late] }, 0)].sort()).toEqual(['CS99_EYES_2', 'CS99_GAZE_2']);
  });

  it('the validator refuses a flicker longer than the shut time', () => {
    expect(() => validateRailFields({ blinks: [b] }, 4, 4)).not.toThrow();
    expect(() => validateRailFields({ blinks: [{ ...b, warnMs: 3000 }] }, 4, 4)).toThrow(/warnMs/);
  });
});

describe('M5: the chute slide (int-beacon, the Gloam\'s chute, user playtest 2026-12-09)', () => {
  // a chute boards at (0,0), slides (1,0) -> (1,1) -> (1,2) over its lip (0,2) to the landing (0,3); the lip's push
  // line sends a step onto it straight back to the landing
  const chute: Pick<MapData, 'conveyors' | 'transitions'> = {
    transitions: [],
    conveyors: [line('slide', [[0, 0], [1, 0], [1, 1], [1, 2], [0, 2], [0, 3]], { ride: 'slide' }),
      line('push', [[0, 2], [0, 3]], { ride: 'slide', keepFacing: true, back: true, text: ['Too slick to climb.'] })],
  };

  it('a step onto the head slides the whole chute to the landing as one forced path', () => {
    const r = rideAt(chute, { x: 0, y: 0 }, new Set());
    expect(r?.line.id).toBe('slide');
    expect(r?.cells).toEqual([{ x: 1, y: 0 }, { x: 1, y: 1 }, { x: 1, y: 2 }, { x: 0, y: 2 }, { x: 0, y: 3 }]);
    expect(r?.transition).toBeUndefined();
  });

  it('a step onto the lip from below pushes straight back to the landing (one way)', () => {
    expect(rideAt(chute, { x: 0, y: 2 }, new Set())?.cells).toEqual([{ x: 0, y: 3 }]);
  });

  it('no roll on the chute or the lip, one at the landing', () => {
    const c = rideCells(chute);
    expect(['0,0', '1,0', '1,1', '1,2', '0,2'].every((k) => c.has(k))).toBe(true);
    expect(c.has('0,3')).toBe(false);
  });

  it('the validator takes a slide, its facing and its line; RED: an unknown ride, a non-boolean facing, a bad text', () => {
    expect(() => validateRailFields({ conveyors: chute.conveyors }, 2, 4)).not.toThrow();
    expect(() => validateRailFields({ conveyors: [line('a', [[0, 0], [1, 0]], { ride: 'sled' as 'slide' })] }, 2, 4)).toThrow(/cart or slide/);
    expect(() => validateRailFields({ conveyors: [line('a', [[0, 0], [1, 0]], { keepFacing: 1 as unknown as boolean })] }, 2, 4)).toThrow(/keepFacing/);
    expect(() => validateRailFields({ conveyors: [line('a', [[0, 0], [1, 0]], { text: 'no' as unknown as string[] })] }, 2, 4)).toThrow(/text/);
  });
});
