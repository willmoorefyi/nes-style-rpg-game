/**
 * CS-3-M (docs/CLASSIC_SITES_PLAN.md 3.1 M5; index Q3): the solver rides the rail lines (rail-only cells cross a
 * chasm), S6 treats a line that needs a flag as a gate, and a line whose far end is reached on foot is bypassed.
 * RED fixtures: a trestle with a deck (walkable), the points' platform reached by a corridor.
 */
import { describe, expect, it } from 'vitest';
import { solveSite, type SiteSolverInput } from '../../src/sites/siteSolver.js';
import type { MapConveyor, MapData, SiteData } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

function map(rows: string[], extra: Partial<MapData>): MapData {
  return createMapData({ id: 'ert-t', width: rows[0].length, height: rows.length,
    collision: rows.join('').split('').map((c) => (c === '#' || c === '~' ? 1 : 8)), entrances: { arrival: [1, 2] },
    transitions: [{ x: 1, y: 1, targetMap: 'overworld', targetEntrance: 'door' }], ...extra });
}
const input = (m: MapData, over: Partial<SiteData> = {}): SiteSolverInput => ({
  site: { id: 'cs99', number: 99, name: 'Test', region: 'ert', band: 'B4', maps: [{ id: m.id, band: 'B4', place: 'mine' }],
    doors: [{ kind: 'world', map: 'overworld', entrance: 'door', target: m.id, targetEntrance: 'arrival' }],
    boss: 'CS99_BOSS', chests: 0, ...over },
  maps: new Map([[m.id, m]]), flags: [], items: [], outsideEntrances: () => new Set(['door']),
});
const boss = { x: 7, y: 2, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true };
const line = (id: string, path: [number, number][], extra: Partial<MapConveyor> = {}): MapConveyor => ({ id, path, ...extra });
// west room x 1-3 | the Gap x 4-5 | east room x 6-8; the trestle on row 2, the return on row 3
const GAP = ['##########', '#...~~...#', '#...~~...#', '#...~~...#', '##########'];
const trestle = [line('out', [[3, 2], [4, 2], [5, 2], [6, 2]]), line('back', [[6, 3], [5, 3], [4, 3], [3, 3]], { back: true })];

describe('M5 in the solver', () => {
  it('the trestle carries the party over the Gap and back; every check holds', () => {
    const r = solveSite(input(map(GAP, { conveyors: trestle, scriptedEncounters: [boss] })));
    expect(r.failures).toEqual([]);
  });

  it('with no line the boss is lost (the Gap blocks walking)', () => {
    expect(solveSite(input(map(GAP, { scriptedEncounters: [boss] }))).checks.S1).toEqual(['door overworld:door: boss:CS99_BOSS unreachable']);
  });

  it('RED: a trestle with a deck (walkable): the ride is bypassed', () => {
    const decked = GAP.map((r) => r.replace(/~/g, '.'));
    expect(solveSite(input(map(decked, { conveyors: trestle, scriptedEncounters: [boss] }))).checks.S6)
      .toEqual(['line out on ert-t is bypassed (its far end ert-t:6,2 is reached without riding it)']);
  });

  it('the points: the flagged line is a gate to its platform, a toggle lever throws it', () => {
    // the cart at (3,2) rides LEFT (with CS99_POINTS) over the Gap's top to a north-east platform (6,1) with a chest,
    // RIGHT (without) to the boss side; each has a return line
    const rows = ['##########', '#...~~.###', '#...~~...#', '#...~~...#', '##########'];
    const lines = [line('left', [[3, 2], [4, 2], [4, 1], [5, 1], [6, 1]], { requiredFlag: 'CS99_POINTS' }),
      line('right', [[3, 2], [4, 2], [5, 2], [6, 2]]),
      line('back', [[6, 3], [5, 3], [4, 3], [3, 3]], { back: true })];
    const m = map(rows, { conveyors: lines, scriptedEncounters: [boss],
      npcs: [{ id: 'c', x: 6, y: 0, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' }],
      inspect: [{ x: 2, y: 0, text: ['The points lever.'], toggleFlag: 'CS99_POINTS' }] });
    // the platform (6,1) joins the boss side at (6,2): the chest is reached either way, so LEFT must be a dead end
    const r = solveSite(input(m));
    expect(r.checks.S6).toEqual(['CS99_POINTS: the gate at ert-t line left is bypassed (every side is reached with CS99_POINTS held off)',
      'line left on ert-t is bypassed (its far end ert-t:6,1 is reached without riding it)',
      'line right on ert-t is bypassed (its far end ert-t:6,2 is reached without riding it)']);
    // walled off from the east room, the platform needs the points and the line (a return line home)
    const walled = map(['##########', '#...~~..##', '#...~~##.#', '#...~~...#', '##########'], { conveyors: [...lines.slice(0, 1),
      line('right', [[3, 2], [4, 2], [4, 3], [5, 3], [6, 3]]),
      line('home', [[7, 1], [6, 1], [5, 1], [5, 2], [5, 3], [4, 3], [3, 3]], { back: true }),
      line('back', [[8, 3], [7, 3], [6, 3], [5, 3], [4, 3], [3, 3]], { back: true })],
    scriptedEncounters: [{ ...boss, x: 7, y: 3 }], npcs: m.npcs, inspect: m.inspect });
    expect(solveSite(input(walled)).failures).toEqual([]);
  });

  it('a one-way slide is needed when it is a loft\'s only way out, though its foot is reached on foot (the Gloam\'s chute)', () => {
    // a rope (a same-map transition at (3,4), a nook off the floor) climbs to the loft x 5-7 of row 1; the slide runs from (7,1) down the
    // rail-only (7,2) to the floor (7,3), which the door's floor reaches on foot
    const rows = ['##########', '#.###...##', '#.#####~##', '#........#', '###.######', '##########'];
    const loft = (extra: MapData['transitions'] = []): MapData => {
      const m = map(rows, { conveyors: [line('slide', [[7, 1], [7, 2], [7, 3]], { ride: 'slide' })],
        scriptedEncounters: [{ ...boss, x: 8, y: 3 }] });
      return { ...m, entrances: { ...m.entrances, loft: [6, 1] },
        transitions: [...m.transitions, { x: 3, y: 4, targetMap: 'ert-t', targetEntrance: 'loft' }, ...extra] };
    };
    const r = solveSite(input(loft()));
    expect(r.checks.S6).toEqual([]);
    expect(r.checks.S2).toEqual([]);
    // RED: a second way out of the loft (a door at (5,1)) makes the slide pointless
    expect(solveSite(input(loft([{ x: 5, y: 1, targetMap: 'overworld', targetEntrance: 'door' }]))).checks.S6)
      .toEqual(['line slide on ert-t is bypassed (its far end ert-t:7,3 is reached without riding it)']);
  });
});
