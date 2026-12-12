/**
 * Classic pass T0 (CS-L210): the main-quest bosses cannot be walked past (src/sites/mainBoss.ts, the S7 equivalent for
 * the classic dungeons). Each boss's findings must equal its row of `tests/fixtures/mainBossFindings.json`, the
 * tranches' to-do measured on mainline's maps (a list that only shrinks: a new finding fails, and so does a listed one
 * that has gone); a converted map takes no new row. RED fixtures: a boss in a room the party walks round, a boss in
 * a one-cell hall.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { MAIN_BOSSES, mainBossApproach } from '../../src/sites/mainBoss.js';
import type { MapData } from '../../src/types/index.js';
import { CLASSIC_MAP_IDS, CLASSIC_PENDING, compiled } from '../helpers/sitesRepo.js';

const FINDINGS = (JSON.parse(readFileSync('tests/fixtures/mainBossFindings.json', 'utf-8')) as
  { findings: Record<string, string[]> }).findings;

describe('T0: a main-quest boss cannot be walked past', () => {
  it('every boss map is a classic dungeon map, converted or pending', () => {
    for (const b of MAIN_BOSSES) expect(CLASSIC_MAP_IDS.has(b.map) || CLASSIC_PENDING.has(b.map), b.map).toBe(true);
  });

  for (const b of MAIN_BOSSES) {
    it(`${b.name} (${b.map})`, () => {
      const found = mainBossApproach(compiled(b.map), b);
      if (CLASSIC_MAP_IDS.has(b.map)) expect(found).toEqual([]);
      expect(found).toEqual(FINDINGS[b.map] ?? []);
    });
  }

  const room = (rows: string[], npc: [number, number]): MapData => ({
    id: 'fx', width: rows[0].length, height: rows.length, layers: [], tilesets: [],
    collision: rows.flatMap((r) => [...r].map((c) => (c === '#' ? 1 : 0))),
    entrances: { arrival: [1, rows.length - 2] }, npcs: [{ id: 'boss', x: npc[0], y: npc[1], sprite: 'x', dialog: [], hideIf: 'B' }],
    transitions: [{ x: 1, y: 1, targetMap: 'out', targetEntrance: 'e' }],
    scriptedEncounters: [{ x: npc[0], y: npc[1], npc: 'boss', flag: 'B', enemies: [] }],
  } as unknown as MapData);
  const boss = { name: 'fx', map: 'fx', flag: 'B', starts: ['arrival'] };

  it('RED: a boss in a room the party walks round is bypassed and wide', () => {
    const m = room(['#####', '#...#', '#...#', '#...#', '#####'], [2, 2]);
    const f = mainBossApproach(m, boss);
    expect(f.some((s) => s.includes('bypassed'))).toBe(true);
    expect(f.some((s) => s.includes('wide'))).toBe(true);
  });

  it('a boss in a one-cell hall, the way on behind it, passes', () => {
    const m = room(['#####', '#.###', '#.###', '#.###', '#####'], [1, 2]);
    expect(mainBossApproach(m, boss)).toEqual([]);
  });
});
