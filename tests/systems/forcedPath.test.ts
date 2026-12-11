/**
 * CS-3-M (docs/CLASSIC_SITES_PLAN.md 3.1 M5, index Q3): the rail lines and the wardens' blinks, pure
 * (`fieldRulesRails.ts`), and their validators (`schemaValidationRails.ts`). RED fixtures: two lines on one cell in
 * the wrong order (the flagged one could never run), a line that ends on another's start, a gap in a path.
 */
import { describe, expect, it } from 'vitest';
import { blinkFlags, blinkState, linesAt, rideAt, rideCells } from '../../src/systems/fieldRulesRails.js';
import { validateRailFields } from '../../src/core/schemaValidationRails.js';
import type { MapBlink, MapConveyor, MapData } from '../../src/types/index.js';
import { gustCells, gustFrom } from '../../src/systems/fieldRulesWind.js';
import { validateWindFields } from '../../src/core/schemaValidationWind.js';
import type { FieldState } from '../../src/systems/fieldRules.js';
import { createMapData } from '../helpers/testUtils.js';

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

// CS-5 (M5 gusts, fieldRulesWind.ts); playtest fix 4 (CS-L180): every step that ends in a blowing gust drifts the
// party 1-2 cells along its direction: with the wind two cells a step, across it on the slant, against it nowhere
describe('M5: gusts', () => {
  const rows = ['#########', '#.......#', '#.......#', '#...o...#', '#.......#', '####.####'];
  const gm = (extra: Partial<MapData> = {}): MapData => createMapData({ id: 'ord-t', width: 9, height: 6,
    collision: rows.join('').split('').map((c) => (c === '#' || c === 'o' ? 1 : 8)),
    gusts: [{ id: 'g', rects: [[1, 1, 3, 4]], dir: 'right', cells: 1, calmFlag: 'CS99_CALM' }], ...extra });
  const st = (flags: string[] = []): FieldState => ({ flags: new Set(flags), items: new Set(), mode: 'walking', vehicles: [] });

  it('drifts the party a cell downwind, stopping in front of a blocker', () => {
    expect(gustFrom(gm(), { x: 2, y: 1 }, st())?.cells).toEqual([{ x: 3, y: 1 }]);
    expect(gustFrom(gm(), { x: 3, y: 1 }, st())?.cells).toEqual([{ x: 4, y: 1 }]);             // out of the gust
    expect(gustFrom(gm(), { x: 3, y: 3 }, st())).toBeNull();                                 // the post at (4, 3)
    expect(gustFrom(gm(), { x: 5, y: 1 }, st())).toBeNull();                                 // outside the gust
  });

  it('against the wind a step gets nowhere, across it drifts on the slant, with it goes two cells', () => {
    const blown = (_from: { x: number; y: number }, to: { x: number; y: number }) => {
      const p = gustFrom(gm(), to, st());
      return p ? p.cells[p.cells.length - 1] : to;
    };
    expect(blown({ x: 4, y: 1 }, { x: 3, y: 1 })).toEqual({ x: 4, y: 1 });                   // into it from downwind
    expect(blown({ x: 2, y: 2 }, { x: 1, y: 2 })).toEqual({ x: 2, y: 2 });                   // a step west, blown back
    expect(blown({ x: 2, y: 1 }, { x: 2, y: 2 })).toEqual({ x: 3, y: 2 });                   // a step south, on the slant
    expect(blown({ x: 1, y: 2 }, { x: 2, y: 2 })).toEqual({ x: 3, y: 2 });                   // with it: two cells
  });

  it('a calm flag stills it, a required flag starts it', () => {
    expect(gustFrom(gm(), { x: 2, y: 1 }, st(['CS99_CALM']))).toBeNull();
    const m = gm({ gusts: [{ id: 'g', rects: [[1, 1, 3, 4]], dir: 'down', cells: 2, requiredFlag: 'CS99_STORM' }] });
    expect(gustFrom(m, { x: 2, y: 1 }, st())).toBeNull();
    expect(gustFrom(m, { x: 2, y: 1 }, st(['CS99_STORM']))?.cells).toEqual([{ x: 2, y: 2 }, { x: 2, y: 3 }]);
  });

  it('a transition on the way ends the drift and is taken; a crack ahead stops it in front', () => {
    const warp = { x: 4, y: 5, targetMap: 'overworld', targetEntrance: 'door' };
    const m = gm({ transitions: [warp], gusts: [{ id: 'g', rects: [[4, 1, 4, 2]], dir: 'down', cells: 2 }] });
    expect(gustFrom(m, { x: 4, y: 1 }, st())?.cells).toEqual([{ x: 4, y: 2 }]);               // the post at (4, 3)
    const n = gm({ transitions: [warp], gusts: [{ id: 'g', rects: [[4, 4, 4, 4]], dir: 'down', cells: 1 }] });
    expect(gustFrom(n, { x: 4, y: 4 }, st())?.transition).toEqual(warp);
    const c = gm({ cracks: [{ id: 'k', cells: [[4, 1]], drop: { map: 'ord-t', entrance: 'a' } }],
      gusts: [{ id: 'g', rects: [[1, 1, 3, 4]], dir: 'right', cells: 2 }] });
    expect(gustFrom(c, { x: 2, y: 1 }, st())?.cells).toEqual([{ x: 3, y: 1 }]);
  });

  it('gust cells roll no battle; the validator refuses a bad gust and a shove (CS-L180)', () => {
    expect(gustCells(gm()).size).toBe(12);
    expect(() => validateWindFields({ gusts: [{ id: 'g', rects: [[1, 1, 3, 4]], dir: 'right', cells: 2 }] }, 9, 6)).not.toThrow();
    expect(() => validateWindFields({ gusts: [{ id: 'g', rects: [[1, 1, 9, 4]], dir: 'right', cells: 1 }] }, 9, 6)).toThrow(/rects/);
    expect(() => validateWindFields({ gusts: [{ id: 'g', rects: [[1, 1, 3, 4]], dir: 'east', cells: 1 }] }, 9, 6)).toThrow(/dir/);
    expect(() => validateWindFields({ gusts: [{ id: 'g', rects: [[1, 1, 3, 4]], dir: 'up', cells: 0 }] }, 9, 6)).toThrow(/cells/);
    expect(() => validateWindFields({ gusts: [{ id: 'g', rects: [[1, 1, 3, 4]], dir: 'up', cells: 6 }] }, 9, 6)).toThrow(/drift/);
  });
});
