/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 4.3, M4, M8's spike G8): the solver on synthetic sites. One-way drops are
 * edges (M4), a same-map transition is a move like any other (G8), and the RED fixtures fail their checks: a pit
 * into a room with no way out (S2), a lever that gates nothing (S4), a stair to a missing entrance (S3), a chest
 * behind a wall (S1).
 */
import { describe, expect, it } from 'vitest';
import { solveSite, type SiteSolverInput } from '../../src/sites/siteSolver.js';
import type { MapData, MapTransition, SiteData } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

/** A map from rows: `#` wall, `.` floor; `entrances` by name. */
function map(id: string, rows: string[], extra: Partial<MapData> = {}): MapData {
  return createMapData({ id, width: rows[0].length, height: rows.length,
    collision: rows.join('').split('').map((c) => (c === '#' ? 1 : 8)), ...extra });
}
const t = (x: number, y: number, targetMap: string, targetEntrance: string): MapTransition =>
  ({ x, y, targetMap, targetEntrance });
const ROOM = ['#######', '#.....#', '#.....#', '#.....#', '#######'];
const site = (maps: MapData[], over: Partial<SiteData> = {}): SiteSolverInput => ({
  site: { id: 'cs99', number: 99, name: 'Test', region: 'a1', band: 'B1', maps: maps.map((m) => ({ id: m.id, band: 'B1', place: 'crypt' })),
    doors: [{ kind: 'world', map: 'overworld', entrance: 'door', target: maps[0].id, targetEntrance: 'arrival' }],
    boss: 'CS99_BOSS', chests: 0, ...over },
  maps: new Map(maps.map((m) => [m.id, m])), flags: [], items: [],
  outsideEntrances: (id) => (id === 'overworld' ? new Set(['door']) : null),
});
const boss = { x: 3, y: 3, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true };

describe('the site solver', () => {
  it('a plain site holds: its boss and chest reachable, a way out from every state', () => {
    const a = map('a1-t', ROOM, { entrances: { arrival: [1, 1] }, transitions: [t(1, 2, 'overworld', 'door')], scriptedEncounters: [boss],
      npcs: [{ id: 'c', x: 5, y: 3, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' }] });
    expect(solveSite(site([a])).failures).toEqual([]);
  });

  it('M4: a one-way drop is an edge, and a way up elsewhere keeps S2', () => {
    const a = map('a1-t', ROOM, { entrances: { arrival: [1, 1], up: [5, 1] }, transitions: [t(1, 3, 'overworld', 'door'), t(3, 1, 'a1-t-b1', 'pit')] });
    const b = map('a1-t-b1', ROOM, { entrances: { pit: [1, 1] }, transitions: [t(5, 3, 'a1-t', 'up')], scriptedEncounters: [boss] });
    const r = solveSite(site([a, b]));
    expect(r.failures).toEqual([]);
    expect(b.transitions.some((x) => x.targetEntrance === 'pit' || (x.targetMap === 'a1-t' && x.x === 1 && x.y === 1))).toBe(false);
  });

  it('G8: a same-map transition (a loop back to the arrival) is a move like any other', () => {
    const a = map('a1-t', ROOM, { entrances: { arrival: [1, 1] }, scriptedEncounters: [boss],
      transitions: [t(1, 3, 'overworld', 'door'), t(5, 1, 'a1-t', 'arrival')] });
    const r = solveSite(site([a]));
    expect(r.failures).toEqual([]);
  });

  it('RED S2: a pit into a room with no way out', () => {
    const a = map('a1-t', ROOM, { entrances: { arrival: [1, 1] }, transitions: [t(1, 3, 'overworld', 'door'), t(3, 1, 'a1-t-b1', 'pit')] });
    const b = map('a1-t-b1', ROOM, { entrances: { pit: [1, 1] }, scriptedEncounters: [boss] });
    const r = solveSite(site([a, b]));
    expect(r.checks.S2.length).toBeGreaterThan(0);
    expect(r.checks.S5).toEqual(['a1-t-b1: no path to a floor with a door']);
  });

  it('RED S4: a lever whose flag gates nothing; S1: a chest walled off', () => {
    const rows = ['#########', '#...#...#', '#...#...#', '#########'];
    const a = map('a1-t', rows, { entrances: { arrival: [1, 1] }, transitions: [t(1, 2, 'overworld', 'door')],
      scriptedEncounters: [{ ...boss, x: 2, y: 2 }],
      inspect: [{ x: 0, y: 1, text: ['A lever.'], setFlag: 'CS99_LEVER' }],
      patches: [{ id: 'p', flag: 'CS99_LEVER', cells: [[8, 1]], terrain: 8 }],
      npcs: [{ id: 'c', x: 6, y: 1, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' }] });
    const r = solveSite(site([a]));
    expect(r.checks.S1).toEqual(['door overworld:door: chest:CHEST_CS99_A unreachable']);
    const opened = map('a1-t', rows, { ...a, patches: [{ id: 'p', flag: 'CS99_LEVER', cells: [[4, 1]], terrain: 8 }] });
    expect(solveSite(site([opened])).failures).toEqual([]);
    const s = map('a1-t', ['#########', '#.......#', '#...#...#', '#########'], { entrances: a.entrances, transitions: a.transitions,
      scriptedEncounters: a.scriptedEncounters, inspect: a.inspect, npcs: a.npcs, patches: [{ id: 'p', flag: 'CS99_LEVER', cells: [[4, 2]], terrain: 8 }] });
    expect(solveSite(site([s])).checks.S4).toEqual(['CS99_LEVER gates nothing (list it in shortcuts)']);
    expect(solveSite(site([s], { shortcuts: ['CS99_LEVER'] })).failures).toEqual([]);
  });

  it('CS-1 fix: out through a door, the party re-enters at another door whose reachNeeds it now holds', () => {
    const tower = map('a1-t', ROOM, { entrances: { arrival: [1, 1] }, transitions: [t(1, 3, 'overworld', 'door')],
      inspect: [{ x: 5, y: 0, text: ['A brazier.'], setFlag: 'CS99_BEACON', once: true }], patches: [] });
    const cove = map('a1-t-b1', ROOM, { entrances: { islet: [1, 1] }, transitions: [t(1, 3, 'overworld', 'islet')], scriptedEncounters: [boss],
      npcs: [{ id: 'c', x: 5, y: 3, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' }] });
    const input = site([tower, cove], { doors: [
      { kind: 'world', map: 'overworld', entrance: 'door', target: 'a1-t', targetEntrance: 'arrival' },
      { kind: 'world', map: 'overworld', entrance: 'islet', target: 'a1-t-b1', targetEntrance: 'islet', reachNeeds: ['CS99_BEACON'] }] });
    input.outsideEntrances = () => new Set(['door', 'islet']);
    expect(solveSite(input).failures).toEqual([]);                // the tower door reaches the cove's chest and boss
    const noLever = { ...input, maps: new Map([['a1-t', { ...tower, inspect: [] }], ['a1-t-b1', cove]]) };
    expect(solveSite(noLever).checks.S1).toContain('door overworld:door: chest:CHEST_CS99_A unreachable');
  });

  it('RED S3: a stair to a missing entrance', () => {
    const a = map('a1-t', ROOM, { entrances: { arrival: [1, 1] }, scriptedEncounters: [boss],
      transitions: [t(1, 3, 'overworld', 'door'), t(5, 1, 'overworld', 'nowhere')] });
    expect(solveSite(site([a])).checks.S3).toEqual(['a1-t (5,1): overworld has no entrance nowhere']);
  });
});
