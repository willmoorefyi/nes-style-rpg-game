/**
 * CS-6 (docs/CLASSIC_SITES_PLAN.md 3.1 M8, site 20): mirage doors are layout only. The false door is floor with a
 * same-map transition back to the start, and a patch on the mirage flag walls it up; the true door is wall that the
 * same flag opens, its transition needing the flag. Before the well's windlass the party is turned back at the
 * mirage, after it the mirage is gone and the true door leads on. The solver proves the windlass a real gate (S6).
 */
import { describe, expect, it } from 'vitest';
import { canEnter, fieldStep, type FieldState } from '../../src/systems/fieldRules.js';
import { solveSite, type SiteSolverInput } from '../../src/sites/siteSolver.js';
import type { MapData, SiteData } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

// W the windlass (1, 1); M the mirage door (3, 0); T the true door (5, 0), wall until the mirage lifts
const ROWS = ['###M#T##', '#W.....#', '#......#', '####.###'];
const m: MapData = createMapData({ id: 'wat-t', width: 8, height: 4,
  collision: ROWS.join('').split('').map((c) => ('#WT'.includes(c) ? 1 : 8)),
  entrances: { arrival: [4, 2], back: [5, 1] },
  inspect: [{ x: 1, y: 1, text: ['A windlass.'], setFlag: 'CS99_MIRAGE', once: true }],
  patches: [{ id: 'mirage', flag: 'CS99_MIRAGE', cells: [[3, 0]], terrain: 1 }, { id: 'true', flag: 'CS99_MIRAGE', cells: [[5, 0]], terrain: 8 }],
  transitions: [{ x: 4, y: 3, targetMap: 'overworld', targetEntrance: 'door' },
    { x: 3, y: 0, targetMap: 'wat-t', targetEntrance: 'arrival' },
    { x: 5, y: 0, targetMap: 'wat-u', targetEntrance: 'arrival', requiredFlag: 'CS99_MIRAGE' }] });
// the vault beyond the true door: its chest and boss, and the stair back
const vault: MapData = createMapData({ id: 'wat-u', width: 4, height: 3, collision: [1, 1, 1, 1, 1, 8, 8, 1, 1, 8, 1, 1],
  entrances: { arrival: [1, 1] }, transitions: [{ x: 1, y: 2, targetMap: 'wat-t', targetEntrance: 'back' }],
  npcs: [{ id: 'c', x: 2, y: 2, sprite: 'chest', dialog: [], chestGold: 10, chestFlag: 'CHEST_CS99_A' }],
  scriptedEncounters: [{ x: 2, y: 1, enemyIds: ['wolf'], flag: 'CS99_BOSS', isBoss: true }] });
const st = (flags: string[]): FieldState => ({ flags: new Set(flags), items: new Set(), mode: 'walking', vehicles: [] });

describe('M8 mirage doors', () => {
  it('the mirage turns the party back until the windlass; then it is wall and the true door is open', () => {
    expect(fieldStep(m, { x: 3, y: 1 }, { x: 3, y: 0 }, st([])).transition?.targetEntrance).toBe('arrival');
    expect(canEnter(m, { x: 5, y: 0 }, 'walking', st([]))).toBe(false);
    expect(canEnter(m, { x: 3, y: 0 }, 'walking', st(['CS99_MIRAGE']))).toBe(false);
    expect(fieldStep(m, { x: 5, y: 1 }, { x: 5, y: 0 }, st(['CS99_MIRAGE'])).transition?.targetMap).toBe('wat-u');
  });

  it('the solver: every check holds, the windlass gates the true door', () => {
    const input: SiteSolverInput = {
      site: { id: 'cs99', number: 99, name: 'Test', region: 'wat', band: 'B6', maps: [{ id: m.id, band: 'B6', place: 'oasis' }, { id: vault.id, band: 'B6', place: 'sandtomb' }],
        doors: [{ kind: 'world', map: 'overworld', entrance: 'door', target: m.id, targetEntrance: 'arrival' }],
        boss: 'CS99_BOSS', chests: 1 } as SiteData,
      maps: new Map([[m.id, m], [vault.id, vault]]), flags: [], items: [], outsideEntrances: () => new Set(['door']),
    };
    const r = solveSite(input);
    expect(r.failures).toEqual([]);
  });
});
