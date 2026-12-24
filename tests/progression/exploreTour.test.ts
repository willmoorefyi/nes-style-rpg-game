/**
 * Pass S1's odds and exploration mechanisms (docs/STEPS_ORIG_PLAN.md D-S1, D-S5): `encounterChance` validation, the
 * curve's per-step fights for chance and legacy odds, and `exploreTour` (variant M) on the travel fixture.
 */
import { describe, it, expect } from 'vitest';
import { execFileSync } from 'node:child_process';
import { loadFixture, fixtureInput } from '../fixtures/quest/loadFixture.js';
import { buildQuestWorld } from '../../src/progression/questData.js';
import { encounterAt, explorationTables, stepFights } from '../../src/progression/questExplore.js';
import { explorationOf, exploreTourTables } from '../../src/progression/questExploreTour.js';
import { validateEncounterOdds } from '../../src/core/encounterValidation.js';
import type { MapData } from '../../src/types/index.js';

const sum = (m: Map<unknown, number>): number => [...m.values()].reduce((a, b) => a + b, 0);

describe('encounterChance validation', () => {
  it('takes an integer 0-255, refuses other values and both fields at once', () => {
    expect(() => validateEncounterOdds('m', { encounterChance: 10 })).not.toThrow();
    expect(() => validateEncounterOdds('m', { encounterChance: 0 })).not.toThrow();
    expect(() => validateEncounterOdds('m', { encounterChance: 256 })).toThrow(/0-255/);
    expect(() => validateEncounterOdds('m', { encounterChance: 2.5 })).toThrow(/0-255/);
    expect(() => validateEncounterOdds('m', { encounterChance: 8, encounterRate: { min: 1, max: 2 } })).toThrow(/not both/);
  });

  it('the map compiler checks the same (map_checks_encounters.chance_errors)', () => {
    const code = 'import sys, json; sys.path.insert(0, "assets-src/tools"); from map_checks_encounters import chance_errors; '
      + 'print(json.dumps([len(chance_errors("m", o)) for o in [{"encounterChance": 10}, {"encounterChance": 256}, '
      + '{"encounterChance": 8, "encounterRate": {"min": 1, "max": 2}}, {}]]))';
    expect(JSON.parse(execFileSync('python3', ['-I', '-c', code], { encoding: 'utf-8' }))).toEqual([0, 1, 1, 0]);
  });
});

describe('per-step fights', () => {
  it('chance / 256 for encounterChance, the legacy 1 / mean otherwise (the same expression as before pass S1)', () => {
    expect(stepFights({ rate: { min: 10, max: 22 }, chance: 10 }, 2)).toBe(2 * 10 / 256);
    expect(stepFights({ rate: { min: 10, max: 22 } }, 2)).toBe(2 / 16);
  });

  it('a zone without odds of its own takes the map\'s chance', () => {
    const map = { id: 'm', width: 4, height: 1, collision: [0, 0, 0, 0], encounterChance: 8,
      encounters: [{ enemies: ['a'], weight: 1 }],
      encounterZones: [{ id: 'z', rects: [[0, 0, 1, 0]], encounters: [{ enemies: ['b'], weight: 1 }] }] } as unknown as MapData;
    expect(encounterAt(map, 0, 0, 'walking')?.chance).toBe(8);
    expect(encounterAt(map, 3, 0, 'walking')?.chance).toBe(8);
  });
});

describe('exploreTour (variant M)', () => {
  const world = loadFixture('travel');
  const site = world.maps.get('site')!;

  it('the tour over the two chests and the stair: 16 stepped cells at 1/20 = 0.8 fights (every cell: 48 / 20)', () => {
    expect(sum(exploreTourTables(site))).toBeCloseTo(16 / 20, 12);
    expect(sum(explorationTables(site))).toBeCloseTo(48 / 20, 12);
  });

  it('explorationOf takes the tour only for a map its globs name', () => {
    expect(sum(explorationOf(['sit*'], site))).toBeCloseTo(0.8, 12);
    expect(sum(explorationOf(['other'], site))).toBeCloseTo(2.4, 12);
    expect(sum(explorationOf(undefined, site))).toBeCloseTo(2.4, 12);
  });

  it('a glob that matches no map is refused', () => {
    const input = fixtureInput('travel');
    (input.quest as { exploreTour?: string[] }).exploreTour = ['nowhere-*'];
    expect(() => buildQuestWorld(input)).toThrow(/exploreTour: nowhere-\* matches no map/);
  });
});
