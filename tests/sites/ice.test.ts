/**
 * CS-4 (docs/CLASSIC_SITES_PLAN.md 3.1 M5 ice, 9.5): glare ice. A step that ends on a slick cell slides on until a
 * blocker (a wall, a chest, a post) stops it in front, or until the first cell that is not slick; a transition on the
 * way is taken; slick cells never roll a battle. The solver follows the slides (a chest reached only by the right
 * slide; S2 fails when a slide strands the party). The scene's FieldSites starts a slide as a cartless ride.
 */
import { describe, expect, it, vi } from 'vitest';
import { isSlick, slickCells, slideFrom } from '../../src/systems/fieldRulesIce.js';
import type { FieldState } from '../../src/systems/fieldRules.js';
import { solveSite, type SiteSolverInput } from '../../src/sites/siteSolver.js';
import { FieldSites } from '../../src/scenes/exploration/FieldSites.js';
import { encounterFreeTiles } from '../../src/scenes/exploration/FieldTiles.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import type { PlayerController } from '../../src/entities/PlayerController.js';
import type { MapData, SiteData } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

// `#` wall, `.` snow floor, `o` a post (a blocking wall cell inside the field); the ice field is x 1-7, y 1-4
function map(rows: string[], extra: Partial<MapData> = {}): MapData {
  return createMapData({ id: 'fir-t', width: rows[0].length, height: rows.length,
    collision: rows.join('').split('').map((c) => (c === '#' || c === 'o' ? 1 : 8)), entrances: { arrival: [4, 5] },
    transitions: [{ x: 4, y: 6, targetMap: 'overworld', targetEntrance: 'door' }],
    slick: [[1, 1, 7, 4]], ...extra });
}
const FIELD = ['#########', '#.......#', '#...o...#', '#.......#', '#.......#', '#.......#', '####.####'];
const last = <T>(a: T[] | undefined): T | undefined => (a ? a[a.length - 1] : undefined);
const st: FieldState = { flags: new Set(), items: new Set(), mode: 'walking', vehicles: [] };

describe('M5 ice: slideFrom', () => {
  it('slides on in the step\'s direction and stops in front of a post', () => {
    const m = map(FIELD);
    expect(isSlick(m, { x: 4, y: 4 })).toBe(true);
    expect(isSlick(m, { x: 4, y: 5 })).toBe(false);
    // up from the snow at (5, 5) onto (5, 4): on to the top wall
    expect(slideFrom(m, { x: 5, y: 5 }, { x: 5, y: 4 }, st)?.cells).toEqual([{ x: 5, y: 3 }, { x: 5, y: 2 }, { x: 5, y: 1 }]);
    // a slide up the post's column stops in front of it
    expect(slideFrom(m, { x: 4, y: 5 }, { x: 4, y: 4 }, st)?.cells).toEqual([{ x: 4, y: 3 }]);
    // west along row 1 to the wall
    expect(slideFrom(m, { x: 5, y: 1 }, { x: 4, y: 1 }, st)?.cells).toEqual([{ x: 3, y: 1 }, { x: 2, y: 1 }, { x: 1, y: 1 }]);
  });

  it('stops on the first cell that is not slick, and is null off the ice or against a blocker', () => {
    const m = map(FIELD, { slick: [[1, 1, 4, 4]] });
    expect(slideFrom(m, { x: 1, y: 3 }, { x: 2, y: 3 }, st)?.cells).toEqual([{ x: 3, y: 3 }, { x: 4, y: 3 }, { x: 5, y: 3 }]);
    expect(slideFrom(m, { x: 6, y: 3 }, { x: 5, y: 3 }, st)).toBeNull();          // (5, 3) is snow
    expect(slideFrom(m, { x: 4, y: 4 }, { x: 4, y: 3 }, st)).toBeNull();          // the post right ahead
    expect(slideFrom(m, { x: 4, y: 4 }, { x: 4, y: 2 }, st)).toBeNull();          // not a single step
  });

  it('a chest stops the slide in front of it; a transition on the way ends it and is taken', () => {
    const chest = { id: 'c', x: 7, y: 3, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' };
    expect(last(slideFrom(map(FIELD, { npcs: [chest] }), { x: 1, y: 3 }, { x: 2, y: 3 }, st)?.cells)).toEqual({ x: 6, y: 3 });
    const warp = { x: 7, y: 1, targetMap: 'fir-t', targetEntrance: 'arrival' };
    const m = map(FIELD, { transitions: [...map(FIELD).transitions, warp] });
    const s = slideFrom(m, { x: 2, y: 1 }, { x: 3, y: 1 }, st);
    expect(last(s?.cells)).toEqual({ x: 7, y: 1 });
    expect(s?.transition).toEqual(warp);
  });

  it('slick cells are encounter-free (a slide is one move)', () => {
    const free = encounterFreeTiles(map(FIELD));
    expect(slickCells(map(FIELD)).size).toBe(28);
    expect(free.has('3,3')).toBe(true);
    expect(free.has('3,5')).toBe(false);
  });
});

const input = (m: MapData): SiteSolverInput => ({
  site: { id: 'cs99', number: 99, name: 'Test', region: 'fir', band: 'B5', maps: [{ id: m.id, band: 'B5', place: 'frost' }],
    doors: [{ kind: 'world', map: 'overworld', entrance: 'door', target: m.id, targetEntrance: 'arrival' }],
    boss: 'CS99_BOSS', chests: 1 } as SiteData,
  maps: new Map([[m.id, m]]), flags: [], items: [], outsideEntrances: () => new Set(['door']),
});

describe('M5 ice in the solver', () => {
  it('a chest on a snow island reached only by the right slides; every check holds', () => {
    // the island (7, 1) is snow beside the wall: reached by sliding east along row 1; the boss on the snow at (1, 4)
    const m = map(FIELD, { slick: [[1, 1, 6, 4], [7, 2, 7, 4]],
      npcs: [{ id: 'c', x: 7, y: 0, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' }],
      scriptedEncounters: [{ x: 1, y: 4, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true }] });
    const r = solveSite(input(m));
    expect(r.failures).toEqual([]);
  });

  it('RED: a slide that never stops at the way in strands the party (S2)', () => {
    // a one-row ice run x 1-6 entered from the snow stem (3, 2) below it; a snow pocket at (7, 1): once on the run
    // the party slides between its west end and the pocket, past the stem, for ever
    const rows = ['#########', '#.......#', '###.#####', '###.#####', '###.#####', '###.#####', '#########'];
    const m = map(rows, { slick: [[1, 1, 6, 1]], entrances: { arrival: [3, 4] },
      transitions: [{ x: 3, y: 5, targetMap: 'overworld', targetEntrance: 'door' }] });
    expect(last(slideFrom(m, { x: 7, y: 1 }, { x: 6, y: 1 }, st)?.cells)).toEqual({ x: 1, y: 1 });
    expect(solveSite(input(m)).checks.S2.length).toBeGreaterThan(0);
  });
});

describe('M5 ice in the scene (FieldSites)', () => {
  it('a step onto the ice starts a cartless ride along the slide', () => {
    const flags = new GameFlags();
    const ride = vi.fn();
    const player = { ride, riding: false } as unknown as PlayerController;
    const sites = new FieldSites(() => flags, { player: () => player });
    sites.setMap(map(FIELD));
    sites.afterStep(5, 4, { x: 5, y: 5 });
    expect(ride).toHaveBeenCalledWith([{ x: 5, y: 3 }, { x: 5, y: 2 }, { x: 5, y: 1 }], 'slide', true);
    expect(sites.riding).toBe(true);
    expect(sites.rideDone()).toBe(true);
    sites.afterStep(5, 5, { x: 5, y: 4 });                                        // off the ice: no slide
    expect(ride).toHaveBeenCalledTimes(1);
  });
});
