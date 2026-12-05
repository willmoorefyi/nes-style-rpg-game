/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 3.1 M2, M3, 3.3): the scene side of levers and plates. A lever's pull sets or
 * clears the game flag, so the patch on it changes the live collision at once (and back for a toggle); a plate's step
 * sets its flag and returns its lines; a new map forgets the sequence progress.
 */
import { describe, expect, it } from 'vitest';
import { GameFlags } from '../../../src/core/GameFlags.js';
import { CollisionMap } from '../../../src/rendering/CollisionMap.js';
import { FieldSites } from '../../../src/scenes/exploration/FieldSites.js';
import { createMapData } from '../../helpers/testUtils.js';

const map = createMapData({
  width: 5, height: 3, collision: [8, 8, 1, 8, 8, 8, 8, 1, 8, 8, 8, 8, 8, 8, 8],
  inspect: [{ x: 1, y: 0, text: ['A stone.'], toggleFlag: 'CS02_W', onText: ['Open.'], offText: ['Shut.'] }],
  patches: [{ id: 'w', flag: 'CS02_W', cells: [[2, 0], [2, 1]], terrain: 8 }],
  sequences: [{ id: 's', cells: [[3, 2], [4, 2]], flag: 'CS06_S', text: ['Click.'] }],
});

describe('FieldSites', () => {
  it('a toggle lever opens and shuts the wall it patches, live', () => {
    const flags = new GameFlags();
    const sites = new FieldSites(() => flags);
    sites.setMap(map);
    const col = new CollisionMap(map, (f) => flags.has(f));
    expect(col.isWalkable(2, 0)).toBe(false);
    expect(sites.inspect(1, 0)).toEqual(['Open.']);
    expect(flags.has('CS02_W')).toBe(true);
    expect(col.isWalkable(2, 0)).toBe(true);
    expect(sites.inspect(1, 0)).toEqual(['Shut.']);
    expect(col.isWalkable(2, 0)).toBe(false);
    expect(sites.inspect(0, 0)).toBeNull();
  });

  it('stones stepped in order set their flag; a new map forgets the progress', () => {
    const flags = new GameFlags();
    const sites = new FieldSites(() => flags);
    sites.setMap(map);
    expect(sites.afterStep(3, 2)).toEqual([]);
    expect(sites.sequenceProgress.get('s')).toBe(1);
    sites.setMap(map);
    expect(sites.sequenceProgress.size).toBe(0);
    sites.afterStep(3, 2);
    expect(sites.afterStep(4, 2)).toEqual(['Click.']);
    expect(flags.has('CS06_S')).toBe(true);
  });
});
