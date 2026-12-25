import { describe, it, expect, vi, beforeEach } from 'vitest';
import { EncounterSystem } from '../../src/systems/EncounterSystem.js';
import { encounterProbability } from '../../src/systems/encounterChance.js';
import { EventBus } from '../../src/core/EventBus.js';
import type { EncounterZone } from '../../src/types/index.js';

/** A scripted rng: the values in turn, then the last one again. */
function seq(...values: number[]): () => number {
  let i = 0;
  return () => values[Math.min(i++, values.length - 1)];
}

describe('encounterProbability (pass S1, D-S1)', () => {
  it('is encounterChance / 256, else the legacy 1 / mean steps, else the fallback, else 1 / 25', () => {
    expect(encounterProbability({ encounterChance: 10 })).toBe(10 / 256);
    expect(encounterProbability({ encounterChance: 0 })).toBe(0);
    expect(encounterProbability({ encounterRate: { min: 10, max: 22 } })).toBe(1 / 16);
    expect(encounterProbability({}, 0.5)).toBe(0.5);
    expect(encounterProbability({})).toBe(1 / 25);
  });
});

describe('EncounterSystem: one roll per counted step (pass S1)', () => {
  let events: EventBus;
  beforeEach(() => { events = new EventBus(); });

  function make(rng: () => number, p: number) {
    const sys = new EncounterSystem(events, rng);
    sys.setChance(p);
    sys.setEncounters([{ enemies: ['goblin'], weight: 1 }]);
    const callback = vi.fn();
    sys.setOnEncounter(callback);
    sys.start();
    return { sys, callback };
  }

  it('the default map probability is 1 / 25', () => {
    expect(new EncounterSystem(events).chance).toBe(1 / 25);
  });

  it('at chance 10/256 a draw of 0.04 misses and 0.03 fires (10/256 = 0.039)', () => {
    const { callback } = make(seq(0.04, 0.03), 10 / 256);
    events.emit('playerMove', { x: 1, y: 1 });
    expect(callback).not.toHaveBeenCalled();
    events.emit('playerMove', { x: 2, y: 1 });
    expect(callback).toHaveBeenCalledWith(['goblin']);
  });

  it('no minimum gap: a battle may follow the last one on the next step (D-S10)', () => {
    const { callback } = make(() => 0, 10 / 256);
    events.emit('playerMove', { x: 1, y: 1 });
    events.emit('playerMove', { x: 2, y: 1 });
    expect(callback).toHaveBeenCalledTimes(2);
  });

  it('a seeded walk of 25,600 steps at 10/256 gives about 1,000 battles (the original\'s overworld: 25.6 steps each)', () => {
    const { callback } = make(seeded(7), 10 / 256);
    for (let i = 0; i < 25600; i++) events.emit('playerMove', { x: 1, y: 1 });
    expect(callback.mock.calls.length).toBeGreaterThan(900);
    expect(callback.mock.calls.length).toBeLessThan(1100);
  });

  it('does not trigger when no encounters set, and stop removes the listener', () => {
    const sys = new EncounterSystem(events, () => 0);
    sys.setChance(1);
    const callback = vi.fn();
    sys.setOnEncounter(callback);
    sys.start();
    events.emit('playerMove', { x: 1, y: 1 });
    expect(callback).not.toHaveBeenCalled();
    sys.setEncounters([{ enemies: ['goblin'], weight: 1 }]);
    sys.stop();
    events.emit('playerMove', { x: 1, y: 1 });
    expect(callback).not.toHaveBeenCalled();
  });

  it('the multiplier scales the probability (mode x boost), 0 rolls nothing, and it is capped at 1', () => {
    const { sys, callback } = make(seq(0.05), 1 / 16);
    sys.setRateMultiplier(0.5);
    expect(sys.stepProbability(1, 1)).toBe(1 / 32);
    events.emit('playerMove', { x: 1, y: 1 });
    expect(callback).not.toHaveBeenCalled();
    sys.setRateMultiplier(2);
    events.emit('playerMove', { x: 1, y: 1 });
    expect(callback).toHaveBeenCalledTimes(1);
    sys.setRateMultiplier(100);
    expect(sys.stepProbability(1, 1)).toBe(1);
    sys.setRateMultiplier(0);
    expect(sys.stepProbability(1, 1)).toBe(0);
  });
});

describe('EncounterSystem zones (T4c)', () => {
  const zone: EncounterZone = { id: 'z', rects: [[0, 0, 4, 4]], encounters: [{ enemies: ['zone_enemy'], weight: 1 }] };

  function makeSystem(rng: () => number, zones: EncounterZone[], p = 1) {
    const events = new EventBus();
    const sys = new EncounterSystem(events, rng);
    sys.setChance(p);
    sys.setEncounters([{ enemies: ['map_enemy'], weight: 1 }]);
    sys.setZones(zones);
    const callback = vi.fn();
    sys.setOnEncounter(callback);
    sys.start();
    return { events, sys, callback };
  }

  it('uses the zone table inside the zone and the map table outside', () => {
    const { events, callback } = makeSystem(() => 0, [zone]);
    events.emit('playerMove', { x: 2, y: 2 });
    expect(callback).toHaveBeenLastCalledWith(['zone_enemy']);
    events.emit('playerMove', { x: 9, y: 9 });
    expect(callback).toHaveBeenLastCalledWith(['map_enemy']);
  });

  it('treats rects as inclusive and picks the first zone that contains the cell', () => {
    const second: EncounterZone = { id: 'z2', rects: [[4, 4, 6, 6]], encounters: [{ enemies: ['second'], weight: 1 }] };
    const { events, sys, callback } = makeSystem(() => 0, [zone, second]);
    expect(sys.zoneAt(4, 4)?.id).toBe('z');
    expect(sys.zoneAt(5, 6)?.id).toBe('z2');
    expect(sys.zoneAt(5, 7)).toBeNull();
    events.emit('playerMove', { x: 6, y: 6 });
    expect(callback).toHaveBeenLastCalledWith(['second']);
  });

  it('a zone rolls its own odds while the party stands in it (chance, legacy rate), else the map\'s', () => {
    const chanced: EncounterZone = { ...zone, id: 'c', encounterChance: 3 };
    const rated: EncounterZone = { id: 'r', rects: [[5, 5, 6, 6]], encounters: zone.encounters, encounterRate: { min: 40, max: 50 } };
    const { sys } = makeSystem(() => 0.5, [chanced, rated], 10 / 256);
    expect(sys.stepProbability(1, 1)).toBe(3 / 256);
    expect(sys.stepProbability(5, 5)).toBe(1 / 45);
    expect(sys.stepProbability(9, 9)).toBe(10 / 256);
  });

  it('counts steps in a zone with a table even when the map has none', () => {
    const events = new EventBus();
    const sys = new EncounterSystem(events, () => 0);
    sys.setChance(1);
    sys.setEncounters([]);
    sys.setZones([zone]);
    const callback = vi.fn();
    sys.setOnEncounter(callback);
    sys.start();
    events.emit('playerMove', { x: 9, y: 9 });
    expect(callback).not.toHaveBeenCalled();
    events.emit('playerMove', { x: 1, y: 1 });
    expect(callback).toHaveBeenCalledWith(['zone_enemy']);
  });

  it('setZones([]) drops the last map zones', () => {
    const { events, sys, callback } = makeSystem(() => 0, [zone]);
    sys.setZones([]);
    events.emit('playerMove', { x: 2, y: 2 });
    expect(callback).toHaveBeenLastCalledWith(['map_enemy']);
  });

  it('rolls group formations from a zone table', () => {
    const groups: EncounterZone = { id: 'g', rects: [[0, 0, 4, 4]],
      encounters: [{ groups: [{ id: 'wolf', min: 3, max: 3 }], weight: 1 }] };
    const { events, callback } = makeSystem(() => 0, [groups]);
    events.emit('playerMove', { x: 0, y: 0 });
    expect(callback).toHaveBeenCalledWith(['wolf', 'wolf', 'wolf']);
  });
});

function seeded(seed: number): () => number {
  let a = seed;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
