/**
 * CS-1L, lesson L3 (docs/CLASSIC_SITES_PLAN.md 18; siteGates.ts, the solver's S6): every flag a mechanic sets is a
 * real gate. RED fixtures: the CS-1 incident (the tower's stair down reached the cove, so the beacon's door gated
 * nothing), a flag with two gates of which one is bypassed by a corridor, and a plate whose opening leads nowhere.
 * The fixed beacon (no stair) passes.
 */
import { describe, expect, it } from 'vitest';
import { solveSite, type SiteSolverInput } from '../../src/sites/siteSolver.js';
import type { MapData, MapTransition, SiteData } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

function map(id: string, rows: string[], extra: Partial<MapData> = {}): MapData {
  return createMapData({ id, width: rows[0].length, height: rows.length,
    collision: rows.join('').split('').map((c) => (c === '#' ? 1 : 8)), ...extra });
}
const t = (x: number, y: number, targetMap: string, targetEntrance: string): MapTransition => ({ x, y, targetMap, targetEntrance });
const ROOM = ['#######', '#.....#', '#.....#', '#.....#', '#######'];
const boss = { x: 3, y: 3, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true };
const chest = (x: number, y: number, f: string) => ({ id: f, x, y, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: f });
const input = (maps: MapData[], over: Partial<SiteData> = {}): SiteSolverInput => ({
  site: { id: 'cs99', number: 99, name: 'Test', region: 'a1', band: 'B1', maps: maps.map((m) => ({ id: m.id, band: 'B1', place: 'crypt' })),
    doors: [{ kind: 'world', map: 'overworld', entrance: 'door', target: maps[0].id, targetEntrance: 'arrival' }],
    boss: 'CS99_BOSS', chests: 0, ...over },
  maps: new Map(maps.map((m) => [m.id, m])), flags: [], items: [],
  outsideEntrances: () => new Set(['door', 'islet']),
});

function beacon(stairDown: boolean): SiteSolverInput {
  const tower = map('a1-t', ROOM, { entrances: { arrival: [1, 1] },
    transitions: [t(1, 3, 'overworld', 'door'), ...(stairDown ? [t(5, 3, 'a1-t-b1', 'islet')] : [])],
    inspect: [{ x: 5, y: 0, text: ['A brazier.'], setFlag: 'CS99_BEACON', once: true }] });
  const cove = map('a1-t-b1', ROOM, { entrances: { islet: [1, 1] }, transitions: [t(1, 3, 'overworld', 'islet')],
    scriptedEncounters: [boss], npcs: [chest(5, 3, 'CHEST_CS99_A')] });
  return input([tower, cove], { doors: [
    { kind: 'world', map: 'overworld', entrance: 'door', target: 'a1-t', targetEntrance: 'arrival' },
    { kind: 'world', map: 'overworld', entrance: 'islet', target: 'a1-t-b1', targetEntrance: 'islet', reachNeeds: ['CS99_BEACON'] }] });
}

describe('L3: gates are real gates (S6)', () => {
  it('the beacon gates the islet door: S6 holds', () => {
    const r = solveSite(beacon(false));
    expect(r.checks.S6).toEqual([]);
    expect(r.failures).toEqual([]);
  });

  it('RED: the CS-1 incident, a stair down past the beacon, so the beacon gates nothing', () => {
    expect(solveSite(beacon(true)).checks.S6).toEqual(['CS99_BEACON gates nothing (no cell, chest, boss or way out is lost with it held off)']);
  });

  it('RED: one lever opens two slabs, and a corridor bypasses the first', () => {
    // rooms A (start) | B | C; the lever's flag opens A|B at x 4 and B|C at x 8; row 3 joins A and B round the slab
    const rows = ['###########', '#...#...#.#', '#...#...#.#', '#.......#.#', '###########'];
    const a = map('a1-t', rows, { entrances: { arrival: [1, 1] }, transitions: [t(1, 2, 'overworld', 'door')],
      scriptedEncounters: [{ ...boss, x: 2, y: 3 }], npcs: [chest(9, 3, 'CHEST_CS99_A')],
      inspect: [{ x: 0, y: 1, text: ['A lever.'], setFlag: 'CS99_SLABS', once: true }],
      patches: [{ id: 'p', flag: 'CS99_SLABS', cells: [[4, 1], [8, 1]], terrain: 8 }] });
    expect(solveSite(input([a])).checks.S6).toEqual(['CS99_SLABS: the gate at a1-t (4,1) is bypassed (every side is reached with CS99_SLABS held off)']);
    const walled = map('a1-t', ['###########', '#...#...#.#', '#...#...#.#', '#...#...#.#', '###########'], {
      entrances: a.entrances, transitions: a.transitions, scriptedEncounters: a.scriptedEncounters, npcs: a.npcs,
      inspect: a.inspect, patches: a.patches });
    expect(solveSite(input([walled])).checks.S6).toEqual([]);
  });

  it('RED: a plate whose passage opens a niche of its own cells only gates nothing', () => {
    const a = map('a1-t', ROOM, { entrances: { arrival: [1, 1] }, transitions: [t(1, 3, 'overworld', 'door')],
      scriptedEncounters: [boss], sequences: [{ id: 's', cells: [[5, 1]], flag: 'CS99_PLATE' }],
      patches: [{ id: 'p', flag: 'CS99_PLATE', cells: [[3, 4]], terrain: 8 }] });
    expect(solveSite(input([a])).checks.S6).toEqual(['CS99_PLATE gates nothing (no cell, chest, boss or way out is lost with it held off)']);
    expect(solveSite(input([a], { shortcuts: ['CS99_PLATE'] })).checks.S6).toEqual([]);
  });
});
