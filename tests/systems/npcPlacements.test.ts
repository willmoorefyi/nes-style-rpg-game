/** CS-7 M10 (herd placements) and the lever's `requiredFlags` (docs/CLASSIC_SITES_PLAN.md 3.1). */
import { describe, expect, it } from 'vitest';
import { entranceCells, herdCells, herdIndex, placeHerd } from '../../src/systems/fieldRulesHerd.js';
import { validateMapSiteFields, siteFieldsOf } from '../../src/core/schemaValidationSites.js';
import { inspectOutcome } from '../../src/systems/fieldRulesSites.js';
import { herdBlocked } from '../../src/sites/siteLoad.js';
import { createMapData } from '../helpers/testUtils.js';
import type { MapNPC } from '../../src/types/index.js';

const npc = (id: string, x: number, y: number, extra: Partial<MapNPC> = {}): MapNPC =>
  ({ id, x, y, sprite: 'mammoth', dialog: ['...'], ...extra }) as MapNPC;
const herd = [
  npc('a', 2, 2, { placements: [[2, 2], [4, 2], [6, 2]] }),
  npc('b', 2, 4, { placements: [[2, 4], [4, 2], [6, 4]] }),
  npc('keeper', 8, 8),
];

describe('M10 herd placements', () => {
  it('the index advances with each entry and wraps', () => {
    const seen = [0, 1, 2, 3].map((e) => herdIndex('a', 3, e));
    expect(seen[3]).toBe(seen[0]);
    expect(new Set(seen.slice(0, 3)).size).toBe(3);
  });

  it('every entry puts each herd NPC on one of its placements, never two on one cell, never on an avoided cell', () => {
    for (let e = 0; e < 9; e++) {
      const out = placeHerd(herd, e, [{ x: 6, y: 2 }]);
      const cells = out.map((n) => `${n.x},${n.y}`);
      expect(new Set(cells).size).toBe(cells.length);
      expect(cells).not.toContain('6,2');
      for (const n of out) {
        if (n.placements) expect(n.placements.some(([x, y]) => x === n.x && y === n.y)).toBe(true);
      }
      expect(out[2]).toBe(herd[2]);
    }
  });

  it('the herd moves between entries and never mutates the list', () => {
    const where = new Set([0, 1, 2].map((e) => { const a = placeHerd(herd, e)[0]; return `${a.x},${a.y}`; }));
    expect(where.size).toBeGreaterThan(1);
    expect(herd[0].x).toBe(2);
  });

  it('herdCells lists every placement; the solver stands a copy on each', () => {
    const map = createMapData({ npcs: herd });
    expect([...herdCells(map)].sort()).toEqual(['2,2', '2,4', '4,2', '6,2', '6,4']);
    const blocked = herdBlocked(map);
    expect(blocked.npcs.map((n) => `${n.x},${n.y}`).sort()).toEqual(['2,2', '2,4', '4,2', '4,2', '6,2', '6,4', '8,8']);
    expect(herdBlocked(createMapData({ npcs: [herd[2]] })).npcs).toEqual([herd[2]]);
  });

  it('entranceCells reads the named entrances', () => {
    expect(entranceCells({ entrances: { door: [3, 9] } })).toEqual([{ x: 3, y: 9 }]);
  });

  it('the validator refuses a bad placement list', () => {
    const v = (n: Record<string, unknown>) => () => validateMapSiteFields({ npcs: [n] }, 10, 10);
    expect(v({ id: 'a', x: 2, y: 2, placements: [[2, 2], [4, 4]] })).not.toThrow();
    expect(v({ id: 'a', x: 2, y: 2, placements: [[2, 2]] })).toThrow(/2 or more/);
    expect(v({ id: 'a', x: 2, y: 2, placements: [[4, 4], [2, 2]] })).toThrow(/own cell/);
    expect(v({ id: 'a', x: 2, y: 2, placements: [[2, 2], [40, 4]] })).toThrow();
    expect(v({ id: 'a', x: 2, y: 2, wander: true, placements: [[2, 2], [4, 4]] })).toThrow(/wandering/);
    expect(siteFieldsOf({ npcs: [{ id: 'a', placements: [[2, 2], [4, 4]] }] })).toContain('npcs.placements');
  });
});

describe('lever requiredFlags (CS-7 M12)', () => {
  const map = { inspect: [{ x: 1, y: 1, text: ['A winch.'], setFlag: 'CAP', requiredFlags: ['W1', 'W2'], blockedText: ['Two wards hold it.'] }] };
  it('blocks until every flag is set, in either order', () => {
    expect(inspectOutcome(map, { x: 1, y: 1 }, new Set())?.lines).toEqual(['Two wards hold it.']);
    expect(inspectOutcome(map, { x: 1, y: 1 }, new Set(['W2']))?.setFlags).toEqual([]);
    expect(inspectOutcome(map, { x: 1, y: 1 }, new Set(['W2', 'W1']))?.setFlags).toEqual(['CAP']);
  });
  it('the validator takes requiredFlags only on a lever', () => {
    expect(() => validateMapSiteFields({ inspect: [{ x: 1, y: 1, text: ['x'], requiredFlags: ['A'] }] }, 4, 4)).toThrow(/only on a lever/);
    expect(() => validateMapSiteFields({ inspect: [{ x: 1, y: 1, text: ['x'], setFlag: 'B', requiredFlags: 'A' }] }, 4, 4)).toThrow();
  });
});
