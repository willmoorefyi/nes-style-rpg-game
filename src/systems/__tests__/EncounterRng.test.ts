import { describe, it, expect } from 'vitest';
import { EncounterTable } from '../EncounterTable.js';
import { EncounterSystem } from '../EncounterSystem.js';
import { EventBus } from '../../core/EventBus.js';

describe('EncounterTable RNG', () => {
  it('uses injected rng for selection', () => {
    const rng = () => 0.75;
    const table = new EncounterTable(rng);
    table.setEntries([
      { enemies: ['goblin'], weight: 1 },
      { enemies: ['orc'], weight: 1 },
    ]);
    expect(table.selectEnemies()).toEqual(['orc']);
  });
});

describe('EncounterSystem RNG', () => {
  it('uses injected rng for the per-step roll (pass S1)', () => {
    const events = new EventBus();
    const met: string[][] = [];
    const system = new EncounterSystem(events, () => 0.05);
    system.setChance(1 / 16);
    system.setEncounters([{ enemies: ['goblin'], weight: 1 }]);
    system.setOnEncounter((e) => met.push(e));
    system.start();
    events.emit('playerMove', { x: 1, y: 1 });
    expect(met).toEqual([['goblin']]);
  });
});
