/**
 * CS-5 (docs/CLASSIC_SITES_PLAN.md 3.1 M5, M9, 9.6): the Eyrie's cracking nest floor and the Stormspire's gusts, in
 * the pure rule, the solver and the scene. A first step onto a crack cell marks it (its display flag shows the split
 * art), a second step drops the party to the crack's `drop`; the marks clear on a new map. The solver keeps the marks
 * in the state (a may-fall edge) and follows the gusts; S2 fails when a drop lands where no way out is reachable.
 */
import { describe, expect, it, vi } from 'vitest';
import { crackStep, crackKey, MAX_CRACK_CELLS } from '../../src/systems/fieldRulesWind.js';
import { validateWindFields } from '../../src/core/schemaValidationWind.js';
import { solveSite, type SiteSolverInput } from '../../src/sites/siteSolver.js';
import { siteReadFlags } from '../../src/sites/siteChecks.js';
import { FieldSites } from '../../src/scenes/exploration/FieldSites.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import type { PlayerController } from '../../src/entities/PlayerController.js';
import type { MapData, SiteData } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

// the nest (upper map): `#` rock, `.` floor; a crack at (4, 2) over the roost (lower map)
const NEST = ['#########', '#.......#', '#.......#', '#.......#', '####.####'];
const ROOST = ['#######', '#.....#', '#.....#', '#######'];
const grid = (rows: string[]): number[] => rows.join('').split('').map((c) => (c === '#' ? 1 : 8));
const nest = (extra: Partial<MapData> = {}): MapData => createMapData({ id: 'ord-nest', width: 9, height: 5,
  collision: grid(NEST), entrances: { arrival: [4, 3], ledge: [1, 1] },
  transitions: [{ x: 4, y: 4, targetMap: 'overworld', targetEntrance: 'door' }],
  cracks: [{ id: 'k', cells: [[4, 2]], drop: { map: 'ord-roost', entrance: 'heap' }, flags: ['CS99_CRACK_A'] }], ...extra });
const roost = (extra: Partial<MapData> = {}): MapData => createMapData({ id: 'ord-roost', width: 7, height: 4,
  collision: grid(ROOST), entrances: { heap: [3, 1], ladder: [1, 2] },
  transitions: [{ x: 1, y: 2, targetMap: 'ord-nest', targetEntrance: 'ledge' }], ...extra });
const input = (maps: MapData[], boss = 'CS99_BOSS'): SiteSolverInput => ({
  site: { id: 'cs99', number: 99, name: 'Test', region: 'ord', band: 'B5', maps: maps.map((m) => ({ id: m.id, band: 'B5', place: 'eyrie' })),
    doors: [{ kind: 'world', map: 'overworld', entrance: 'door', target: 'ord-nest', targetEntrance: 'arrival' }], boss, chests: 0 } as SiteData,
  maps: new Map(maps.map((m) => [m.id, m])), flags: [], items: [], outsideEntrances: () => new Set(['door']),
});

describe('M9: crackStep', () => {
  it('the first step marks the cell and shows its flag; the second drops the party', () => {
    const first = crackStep(nest(), { x: 4, y: 2 }, new Set());
    expect(first?.fall).toBeUndefined();
    expect(first?.showFlags).toEqual(['CS99_CRACK_A']);
    expect(first?.lines.length).toBeGreaterThan(0);
    expect(first?.marked.has(crackKey({ x: 4, y: 2 }))).toBe(true);
    expect(crackStep(nest(), { x: 4, y: 2 }, first!.marked)?.fall).toEqual({ map: 'ord-roost', entrance: 'heap' });
    expect(crackStep(nest(), { x: 3, y: 2 }, new Set())).toBeNull();
  });

  it('the validator caps a map at six crack cells and wants one flag per cell', () => {
    const cells = Array.from({ length: MAX_CRACK_CELLS + 1 }, (_, i) => [1 + i, 1] as [number, number]);
    const drop = { map: 'ord-roost', entrance: 'heap' };
    expect(() => validateWindFields({ cracks: [{ id: 'k', cells: cells.slice(0, 6), drop }] }, 9, 5)).not.toThrow();
    expect(() => validateWindFields({ cracks: [{ id: 'k', cells, drop }] }, 9, 5)).toThrow(/at most 6/);
    expect(() => validateWindFields({ cracks: [{ id: 'k', cells: [[1, 1]], drop, flags: ['A', 'B'] }] }, 9, 5)).toThrow(/one flag/);
    expect(() => validateWindFields({ cracks: [{ id: 'k', cells: [[1, 1]], drop: { map: 'x' } }] }, 9, 5)).toThrow(/drop/);
  });

  it('a crack\'s display flags are no gate (S4 does not ask for them)', () => {
    const maps = new Map([['ord-nest', nest()]]);
    expect(siteReadFlags(maps)).not.toContain('CS99_CRACK_A');
  });
});

describe('M9 and M5 in the solver', () => {
  it('the boss is reached only by falling through the crack; every check holds (a ladder climbs back)', () => {
    const r = solveSite(input([nest(), roost({ scriptedEncounters: [{ x: 5, y: 1, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true }] })]));
    expect(r.failures).toEqual([]);
  });

  it('RED: a drop into a pit with no way back strands the party (S2)', () => {
    const pit = roost({ transitions: [], scriptedEncounters: [{ x: 5, y: 1, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true }] });
    expect(solveSite(input([nest(), pit])).checks.S2.length).toBeGreaterThan(0);
  });

  it('a gust carries the party past a gap it cannot walk back over; its calm lever is a real gate', () => {
    // the hall: a gust (x 1-2, y 1) blows east 4 cells over the ledge row; the chest stands at the row's end
    const rows = ['#########', '#.......#', '#.#####.#', '#.......#', '####.####'];
    const m = createMapData({ id: 'ord-nest', width: 9, height: 5, collision: grid(rows), entrances: { arrival: [4, 3] },
      transitions: [{ x: 4, y: 4, targetMap: 'overworld', targetEntrance: 'door' }],
      gusts: [{ id: 'g', rects: [[1, 1, 7, 1]], dir: 'left', cells: 6, calmFlag: 'CS99_CALM' }],
      npcs: [{ id: 'c', x: 7, y: 0, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' }],
      inspect: [{ x: 4, y: 2, text: ['A wheel.'], setFlag: 'CS99_CALM', once: true }],
      scriptedEncounters: [{ x: 5, y: 3, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true }] });
    expect(solveSite(input([m])).failures).toEqual([]);
    const noLever = { ...m, inspect: [] };
    expect(solveSite(input([noLever])).checks.S1.length).toBeGreaterThan(0);          // the chest is lost to the wind
  });
});

describe('M9 and M5 in the scene (FieldSites)', () => {
  it('a crack creaks, shows its flag, and drops the party on the second step; a new map clears the marks', () => {
    const flags = new GameFlags();
    const transition = vi.fn();
    const sites = new FieldSites(() => flags, { transition });
    sites.setMap(nest());
    expect(sites.afterStep(4, 2, { x: 4, y: 3 }).length).toBeGreaterThan(0);
    expect(flags.has('CS99_CRACK_A')).toBe(true);
    expect(transition).not.toHaveBeenCalled();
    sites.afterStep(4, 3, { x: 4, y: 2 });
    sites.afterStep(4, 2, { x: 4, y: 3 });
    expect(transition).toHaveBeenCalledWith({ x: 4, y: 2, targetMap: 'ord-roost', targetEntrance: 'heap' });
    sites.setMap(nest());
    expect(flags.has('CS99_CRACK_A')).toBe(false);
    sites.afterStep(4, 2, { x: 4, y: 3 });
    expect(transition).toHaveBeenCalledTimes(1);
  });

  it('a gust pushes the hero as a ride; only its end cell rolls a battle', () => {
    const flags = new GameFlags();
    const ride = vi.fn();
    const player = { ride, riding: false } as unknown as PlayerController;
    const sites = new FieldSites(() => flags, { player: () => player });
    const m = nest({ cracks: undefined, gusts: [{ id: 'g', rects: [[1, 1, 3, 3]], dir: 'right', cells: 3 }] });
    sites.setMap(m);
    const filter = sites.encounterFilter(() => true);
    sites.afterStep(2, 2, { x: 2, y: 3 });
    expect(ride).toHaveBeenCalledWith([{ x: 3, y: 2 }, { x: 4, y: 2 }, { x: 5, y: 2 }], 'slide', true);
    expect(filter(4, 2)).toBe(false);
    expect(filter(5, 2)).toBe(true);
    expect(sites.rideDone()).toBe(true);
    expect(filter(4, 2)).toBe(true);
  });
});
