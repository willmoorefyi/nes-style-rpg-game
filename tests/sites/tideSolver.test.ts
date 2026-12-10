/**
 * CS-6 (docs/CLASSIC_SITES_PLAN.md 3.1 M11, 9.7): the site solver over the step counters. Its states carry the tide
 * and the flames (D-CS6: per map, never saved), so S2 / S2' hold in every tide state and with every flame out. A
 * flame's start flag is a mechanic for S6 (the ice seal its lit flag opens is its gate); the tide's flag is no gate
 * (S4 leaves it out). RED: an islet of one cell strands the party at high tide; an ice seal with no brazier beyond it
 * strands it once the flame is out.
 */
import { describe, expect, it } from 'vitest';
import { solveSite, type SiteSolverInput } from '../../src/sites/siteSolver.js';
import type { MapData, SiteData } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

function map(rows: string[], extra: Partial<MapData>): MapData {
  return createMapData({ id: 'wat-t', width: rows[0].length, height: rows.length,
    collision: rows.join('').split('').map((c) => ('#B|C'.includes(c) ? 1 : 8)), ...extra });
}
const chest = (x: number, y: number) => ({ id: 'c', x, y, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' });
const boss = (x: number, y: number) => ({ x, y, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true });
const input = (m: MapData): SiteSolverInput => ({
  site: { id: 'cs99', number: 99, name: 'Test', region: 'wat', band: 'B6', maps: [{ id: m.id, band: 'B6', place: 'lagoon' }],
    doors: [{ kind: 'world', map: 'overworld', entrance: 'door', target: m.id, targetEntrance: 'arrival' }],
    boss: 'CS99_BOSS', chests: 1 } as SiteData,
  maps: new Map([[m.id, m]]), flags: [], items: [], outsideEntrances: () => new Set(['door']),
});

// the ford (3, 1) floods at high tide; the islet beyond it holds the chest and the boss
const TIDE = ['#######', '#..~.C#', '#.##.##', '#.#####'];
const tide = (rows: string[]): MapData => map(rows, { entrances: { arrival: [1, 2] },
  transitions: [{ x: 1, y: 3, targetMap: 'overworld', targetEntrance: 'door' }],
  patches: [{ id: 'flood', flag: 'CS99_HIGH', cells: [[3, 1]], terrain: 1 }],
  tide: { period: 3, highFlag: 'CS99_HIGH' }, npcs: [chest(5, 1)], scriptedEncounters: [boss(4, 1)] });

// a brazier (1, 1) lights the flame that opens the ice seal (4, 1); a second brazier (7, 2) relights it beyond
const FLAME = ['##########', '#B..|...C#', '##.####B##', '##.#######'];
const flame = (rows: string[], inside = true): MapData => map(rows, { entrances: { arrival: [2, 2] },
  transitions: [{ x: 2, y: 3, targetMap: 'overworld', targetEntrance: 'door' }],
  inspect: [{ x: 1, y: 1, text: ['A brazier.'], setFlag: 'CS99_KINDLE' },
    ...(inside ? [{ x: 7, y: 2, text: ['A brazier.'], setFlag: 'CS99_KINDLE' }] : [])],
  patches: [{ id: 'seal', flag: 'CS99_FLAME', cells: [[4, 1]], terrain: 8 }],
  timers: [{ id: 'f', startFlag: 'CS99_KINDLE', litFlag: 'CS99_FLAME', steps: 6 }],
  npcs: [chest(8, 1)], scriptedEncounters: [boss(6, 1)] });

describe('M11 in the solver', () => {
  it('a tidal ford to a two-cell islet: every check holds in both tide states', () => {
    const r = solveSite(input(tide(TIDE)));
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(6);
  });

  it('RED: a one-cell islet strands the party when the tide comes in (S2)', () => {
    expect(solveSite(input(tide(['#######', '#..~.C#', '#.#####', '#.#####']))).checks.S2.length).toBeGreaterThan(0);
  });

  it('a flame-lit ice seal with a brazier beyond it: every check holds, the kindling is a real gate (S6)', () => {
    const r = solveSite(input(flame(FLAME)));
    expect(r.failures).toEqual([]);
  });

  it('RED: with no brazier beyond the seal the party is shut in once the flame is out (S2)', () => {
    expect(solveSite(input(flame(FLAME, false))).checks.S2.length).toBeGreaterThan(0);
  });
});
