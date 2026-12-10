/**
 * CS-6 (docs/CLASSIC_SITES_PLAN.md 3.1 M11): the scene side of the step counters. A brazier's start flag lights the
 * flame in memory only (never a game flag, so never saved); the lit flag opens the ice seal's patch in the live
 * collision and in the field state the gates read (`fieldStateOf` through `fieldDerived`), and shuts it again after
 * its steps; a map load puts it out. The tide's patch floods and drains a ford over a full turn, and the collision,
 * the field rules and `has` agree on every step.
 */
import { describe, expect, it } from 'vitest';
import { GameFlags } from '../../../src/core/GameFlags.js';
import { CollisionMap } from '../../../src/rendering/CollisionMap.js';
import { FieldSites } from '../../../src/scenes/exploration/FieldSites.js';
import { derivedOf } from '../../../src/scenes/exploration/fieldDerived.js';
import { canEnter } from '../../../src/systems/fieldRules.js';
import { createMapData } from '../../helpers/testUtils.js';

const flame = createMapData({
  width: 5, height: 1, collision: [8, 8, 1, 8, 8],
  inspect: [{ x: 0, y: 0, text: ['A cold brazier.'], setFlag: 'CS26_KINDLE', onText: ['It flares up.'] }],
  patches: [{ id: 'seal', flag: 'CS26_FLAME', cells: [[2, 0]], terrain: 8 }],
  timers: [{ id: 'f', startFlag: 'CS26_KINDLE', litFlag: 'CS26_FLAME', steps: 4 }],
});

const tide = createMapData({
  width: 3, height: 1, collision: [8, 8, 8],
  patches: [{ id: 'flood', flag: 'CS21_HIGH', cells: [[1, 0]], terrain: 1 }],
  tide: { period: 2, highFlag: 'CS21_HIGH' },
});

describe('FieldSites counters', () => {
  it('a lit flame opens the seal for its steps; the start flag never reaches the game flags', () => {
    const flags = new GameFlags();
    const sites = new FieldSites(() => flags);
    sites.setMap(flame);
    const col = new CollisionMap(flame, (f) => sites.has(f));
    expect(col.isWalkable(2, 0)).toBe(false);
    expect(sites.inspect(0, 0)).toEqual(['It flares up.']);
    expect(flags.toJSON()).toEqual({});                       // nothing to save
    expect(col.isWalkable(2, 0)).toBe(true);
    expect([...derivedOf(flags)]).toEqual(['CS26_FLAME']);
    for (let i = 0; i < 3; i++) sites.afterStep(1, 0);
    expect(sites.has('CS26_FLAME')).toBe(true);
    sites.afterStep(1, 0);
    expect(sites.has('CS26_FLAME')).toBe(false);
    expect(col.isWalkable(2, 0)).toBe(false);
    sites.inspect(0, 0);                                      // relit
    expect(col.isWalkable(2, 0)).toBe(true);
    sites.setMap(flame);                                      // a map load (or a save load): out again
    expect(sites.has('CS26_FLAME')).toBe(false);
    expect(Object.keys(flags.getAll())).toEqual([]);
  });

  it('the tide floods and drains the ford; collision, rules and has agree on every step', () => {
    const flags = new GameFlags();
    const sites = new FieldSites(() => flags);
    sites.setMap(tide);
    const col = new CollisionMap(tide, (f) => sites.has(f));
    const seen: boolean[] = [];
    for (let i = 0; i < 8; i++) {
      const high = sites.has('CS21_HIGH');
      const st = { flags: new Set([...Object.keys(flags.getAll()), ...derivedOf(flags)]), items: new Set<string>(), mode: 'walking' as const, vehicles: [] };
      expect(col.isWalkable(1, 0)).toBe(!high);
      expect(canEnter(tide, { x: 1, y: 0 }, 'walking', st)).toBe(!high);
      seen.push(high);
      sites.afterStep(0, 0);
    }
    expect(seen).toEqual([false, false, true, true, false, false, true, true]);
    expect(Object.keys(flags.getAll())).toEqual([]);
    sites.clear();
    expect([...derivedOf(flags)]).toEqual([]);
  });
});
