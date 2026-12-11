/**
 * Playtest fix 4 (docs/CLASSIC_SITES_PLAN.md CS-L160; the user's rule 37): S7, a site boss can never be walked past.
 * With the boss flag unset and its trigger cell shut, nothing beyond it may be reached, and the trigger and the cell
 * before it sit in a single-file approach (no walkable side cell). RED fixtures: a 2-wide hall with a 1-cell trigger
 * (the round-4 playtest's lagoon, galleon, oasis and Hrimfell), a 1-cell neck whose approach cell stands in the open
 * room, a trigger in a side pocket, a trigger in the open room.
 */
import { describe, expect, it } from 'vitest';
import { solveSite, type SiteSolverInput } from '../../src/sites/siteSolver.js';
import type { MapData, SiteData } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

/** A map from rows: `#` wall, `.` floor, `~` water (blocks); `entrances` by name. */
function map(rows: string[], extra: Partial<MapData> = {}): MapData {
  return createMapData({ id: 'a1-t', width: rows[0].length, height: rows.length,
    collision: rows.join('').split('').map((c) => (c === '#' ? 1 : c === '~' ? 2 : 8)), ...extra });
}
const input = (m: MapData, bossCheck = true): SiteSolverInput => ({
  site: { id: 'cs99', number: 99, name: 'Test', region: 'a1', band: 'B1', maps: [{ id: m.id, band: 'B1', place: 'crypt' }],
    doors: [{ kind: 'world', map: 'overworld', entrance: 'door', target: m.id, targetEntrance: 'arrival' }],
    boss: 'CS99_BOSS', chests: 1 } as SiteData,
  maps: new Map([[m.id, m]]), flags: [], items: [], bossCheck,
  outsideEntrances: (id) => (id === 'overworld' ? new Set(['door']) : null),
});
const boss = (x: number, y: number) => ({ x, y, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true });
const chest = (x: number, y: number) => ({ id: 'c', x, y, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' });
/** The hall (rows 1-3) beyond the approach (rows 4-7), the stair foot (rows 8-9), its way out at (1, 9). */
const site = (approach: string[], bx: number, by: number) => map(
  ['#########', '#...C...#', '#.......#', '#.......#', ...approach, '#.......#', '#.......#', '#########'],
  { entrances: { arrival: [4, 8] }, transitions: [{ x: 1, y: 9, targetMap: 'overworld', targetEntrance: 'door' }],
    scriptedEncounters: [boss(bx, by)], npcs: [chest(4, 1)] });

describe('S7: the boss on a single-file approach', () => {
  it('a bridge one cell wide over water, the trigger in its middle: holds', () => {
    const r = solveSite(input(site(['#~~~.~~~#', '#~~~.~~~#', '#~~~.~~~#', '#~~~.~~~#'], 4, 5)));
    expect(r.checks.S7).toEqual([]);
    expect(r.failures).toEqual([]);
  });

  it('RED: a 2-wide hall with a 1-cell trigger is walked past', () => {
    const r = solveSite(input(site(['###..####', '###..####', '###..####', '###..####'], 4, 5)));
    expect(r.checks.S7).toEqual([
      'CS99_BOSS: bypassed (every cell, chest and way out is reached without stepping on a1-t (4,5))',
      'CS99_BOSS trigger a1-t (4,5): nothing lies beyond it (every neighbour is reached without the fight)',
      'CS99_BOSS trigger a1-t (4,5): approached from 3 cells (4,6 4,4 3,5), not single file',
    ]);
  });

  it('RED: a 1-cell neck whose approach cell stands in the open room', () => {
    const r = solveSite(input(site(['#.......#', '#.......#', '####.####', '#.......#'], 4, 6)));
    expect(r.checks.S7).toEqual(['CS99_BOSS trigger a1-t (4,6): a walkable side cell (5,7 3,7) beside the trigger or its approach (4,7), not single file']);
  });

  it('RED: a trigger in a side pocket guards nothing', () => {
    const pocket = map(['#########', '#...C...#', '#.......#', '#.......#', '#.......#', '##.######', '#########'],
      { entrances: { arrival: [4, 4] }, transitions: [{ x: 1, y: 4, targetMap: 'overworld', targetEntrance: 'door' }],
        scriptedEncounters: [boss(2, 5)], npcs: [chest(4, 1)] });
    expect(solveSite(input(pocket)).checks.S7).toEqual([
      'CS99_BOSS: bypassed (every cell, chest and way out is reached without stepping on a1-t (2,5))',
      'CS99_BOSS trigger a1-t (2,5): nothing lies beyond it (every neighbour is reached without the fight)',
      'CS99_BOSS trigger a1-t (2,5): a walkable side cell (3,4) beside the trigger or its approach (2,4), not single file',
    ]);
  });

  it('S7 runs only when asked (the repository loader sets bossCheck; synthetic fixtures leave it off)', () => {
    expect(solveSite(input(site(['###..####', '###..####', '###..####', '###..####'], 4, 5), false)).checks.S7).toEqual([]);
  });
});
