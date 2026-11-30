/**
 * Every `nonLoadBearing` entry that names a cell (`at`, off the world map) must name a record of its kind standing on
 * that cell of the compiled map, at the cell the mutation suite gives the element (`questMutateGeneric`: a gate, npc
 * or transition at its own cell, a patch at its first cell). A map rebuilt with its records moved leaves the old cells
 * behind, the entries match nothing and the integrator's `--mutate` reports the elements UNCAUGHT (steps-s13-fix: pass
 * S1-2's new Temple of Fiends moved Garland, the time gate and the hour keeper, and their three entries went stale).
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { loadMaps } from '../../src/progression/questMaps.js';
import type { MapData } from '../../src/types/index.js';

type Entry = { map: string; kind: string; at?: [number, number]; ref?: string; element?: string };
const quest = parse(readFileSync('assets/data/quest.yaml', 'utf-8')) as {
  stages: Array<{ id: string; nonLoadBearing?: Entry[]; entry?: { map: string; x?: number; y?: number } }>;
};
const maps = new Map<string, MapData>(loadMaps(process.cwd(), false).map((m) => [m.id, m]));

/** The records of `kind` on `m` standing on (x, y), by the mutation suite's cell for that kind. */
function recordsAt(m: MapData, kind: string, x: number, y: number): number {
  const on = (r: { x: number; y: number }): boolean => r.x === x && r.y === y;
  if (kind === 'gate') return (m.keyItemGates ?? []).filter(on).length;
  if (kind === 'npc') return (m.npcs ?? []).filter(on).length;
  if (kind === 'transition') return m.transitions.filter(on).length;
  if (kind === 'patch') return (m.patches ?? []).filter((p) => p.cells[0][0] === x && p.cells[0][1] === y).length;
  return -1;
}

describe('nonLoadBearing cells', () => {
  const entries = quest.stages.flatMap((s) => (s.nonLoadBearing ?? [])
    .filter((n) => n.at && n.map !== 'overworld' && n.kind !== 'quest').map((n) => ({ ...n, stage: s.id })));

  it('lists cell entries to check', () => {
    expect(entries.length).toBeGreaterThan(30);
  });

  it.each(entries.map((n) => [`${n.stage} ${n.map} ${n.kind} (${n.at![0]}, ${n.at![1]})`, n] as const))(
    '%s names a record on its cell', (_label, n) => {
      const m = maps.get(n.map);
      expect(m, `${n.map}: no such map`).toBeDefined();
      expect(recordsAt(m!, n.kind, n.at![0], n.at![1]), `${n.stage} ${n.map} ${n.kind} at ${n.at}`).toBeGreaterThan(0);
    });

  it('the Temple of Fiends entries stand on S1-2\'s records: Garland, the time gate, the hour keeper, the stair', () => {
    const t = maps.get('temple-of-fiends')!;
    const garland = t.npcs.find((n) => n.id === 'garland')!;
    const keeper = t.npcs.find((n) => n.id === 'hour_keeper')!;
    const gate = t.keyItemGates!.find((g) => g.requiredFlags?.includes('EARTH_CRYSTAL_LIT'))!;
    const stair = t.transitions.find((x) => x.targetMap === 'past-temple-1')!;
    const cells = entries.filter((n) => n.map === 'temple-of-fiends').map((n) => `${n.stage} ${n.kind} ${n.at}`);
    expect(cells.sort()).toEqual([
      `S0 npc ${garland.x},${garland.y}`, `S0 transition ${stair.x},${stair.y}`,
      `S29 gate ${gate.x},${gate.y}`, `S29 npc ${keeper.x},${keeper.y}`,
      'S0 gate 14,12',   // pass CG-2: the Mystic Key room's door (optional loot)
    ].sort());
    // S30's `--stage` entry is the `time_gate` arrival below the gate, as the comment in quest.yaml says
    const s30 = quest.stages.find((s) => s.id === 'S30')!.entry!;
    expect([s30.x, s30.y]).toEqual([gate.x, gate.y + 1]);
  });
});
