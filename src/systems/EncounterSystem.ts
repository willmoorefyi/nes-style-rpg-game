import type { EventBus } from '../core/EventBus.js';
import type { EncounterEntry, EncounterZone, FieldMode } from '../types/index.js';
import { EncounterTable } from './EncounterTable.js';
import { encounterProbability } from './encounterChance.js';

/** The modes a zone (or the map's own table) applies to when it names none (QUEST 3.4: walking and canoe). */
export const DEFAULT_ZONE_MODES: readonly FieldMode[] = ['walking', 'canoe'];

/** Whether a zone's table applies to a party in `mode` (`EncounterZone.modes`, GAP-6). */
export function zoneAppliesTo(zone: Pick<EncounterZone, 'modes'>, mode: FieldMode): boolean {
  return (zone.modes ?? DEFAULT_ZONE_MODES).includes(mode);
}

interface ZoneTable { zone: EncounterZone; table: EncounterTable; p: number }

/**
 * Random battles as the original rolls them (pass S1, docs/STEPS_ORIG_PLAN.md 5.1, D-S1): one independent roll per counted
 * step, a battle when `rng() < p x multiplier`, where p is the cell's zone's or the map's per-step probability
 * (`encounterProbability`: `encounterChance / 256`, else the legacy `encounterRate`'s 1 / mean). No countdown, no
 * minimum gap (D-S10). One rng draw per counted step, then the table's draws on a battle: deterministic for an
 * injected rng.
 */
export class EncounterSystem {
  /** The map's own per-step probability. */
  private p = encounterProbability({});
  private table: EncounterTable;
  private zones: ZoneTable[] = [];
  private events: EventBus;
  private onEncounter: ((enemies: string[]) => void) | null = null;
  private rng: () => number;
  private rateMultiplier = 1.0;
  /** Tiles where a step is not a step (warps, gates, scripted battles): no roll and no battle there. */
  private stepFilter: ((x: number, y: number) => boolean) | null = null;
  /** The party's field mode: zones apply by their `modes`; the map's own table on foot and by canoe. */
  private mode: FieldMode = 'walking';
  /** The mode the step just taken ends in (the field rules: boarding, the canoe, a dock), or null when unknown. */
  private stepMode: ((x: number, y: number) => FieldMode | null) | null = null;

  constructor(events: EventBus, rng: () => number = Math.random) {
    this.events = events;
    this.rng = rng;
    this.table = new EncounterTable(rng);
  }

  /** The map's per-step battle probability (every map load: `encounterProbability(map)`). */
  setChance(p: number): void {
    this.p = p;
  }

  /** The map's per-step probability now. */
  get chance(): number {
    return this.p;
  }

  /** Set the encounter rate multiplier (the mode's times the Encounters boost: 0 = no encounters, 2 = twice). */
  setRateMultiplier(multiplier: number): void {
    this.rateMultiplier = multiplier;
  }

  setEncounters(entries: EncounterEntry[]): void {
    this.table.setEntries(entries);
  }

  /** One table per zone, sharing the RNG; the first zone whose rects contain the cell wins. A zone's probability is
   *  its own, else the map's at the time of the call (set the map's chance first). */
  setZones(zones: EncounterZone[]): void {
    this.zones = zones.map((zone) => {
      const table = new EncounterTable(this.rng);
      table.setEntries(zone.encounters);
      return { zone, table, p: encounterProbability(zone, this.p) };
    });
  }

  /** The party's field mode now (the exploration scene sets it every frame, beside the rate multiplier). */
  setMode(mode: FieldMode): void {
    this.mode = mode;
  }

  /**
   * `playerMove` fires before the scene applies the step's mode change, so the cell is looked up in the mode the step
   * ends in (P2-01: the step onto a river cell by canoe used the walking zones, where the river is a hole).
   */
  setStepModeResolver(resolver: ((x: number, y: number) => FieldMode | null) | null): void {
    this.stepMode = resolver;
  }

  /** The zone containing (x, y) for the current mode, or null for the map's own table. */
  zoneAt(x: number, y: number): EncounterZone | null {
    return this.zoneTableAt(x, y)?.zone ?? null;
  }

  setOnEncounter(callback: (enemies: string[]) => void): void {
    this.onEncounter = callback;
  }

  /** `filter(x, y)` is true where a step counts; null counts every step. */
  setStepFilter(filter: ((x: number, y: number) => boolean) | null): void {
    this.stepFilter = filter;
  }

  start(): void {
    this.events.on('playerMove', this.handleMove);
  }

  stop(): void {
    this.events.off('playerMove', this.handleMove);
  }

  /** The per-step probability a counted step onto (x, y) rolls in the current mode, multiplier included (0 when the
   *  cell has no table). */
  stepProbability(x: number, y: number): number {
    const zone = this.zoneTableAt(x, y);
    const table = zone?.table ?? (DEFAULT_ZONE_MODES.includes(this.mode) ? this.table : null);
    if (!table || table.isEmpty || this.rateMultiplier <= 0) return 0;
    return Math.min(1, (zone?.p ?? this.p) * this.rateMultiplier);
  }

  private handleMove = (pos: { x: number; y: number }): void => {
    const ending = this.stepMode?.(pos.x, pos.y);
    if (ending) this.mode = ending;
    const zone = this.zoneTableAt(pos.x, pos.y);
    // outside every zone of this mode: the map's own table, which only applies on foot and by canoe
    const table = zone?.table ?? (DEFAULT_ZONE_MODES.includes(this.mode) ? this.table : null);
    // no table where the player stands (a map or zone without encounters): steps don't count there
    if (!table || table.isEmpty) return;
    if (this.stepFilter && !this.stepFilter(pos.x, pos.y)) return;
    if (this.rateMultiplier <= 0) return; // Encounters Off
    const p = Math.min(1, (zone?.p ?? this.p) * this.rateMultiplier);
    if (this.rng() >= p) return;
    const enemies = table.selectEnemies();
    if (enemies.length > 0 && this.onEncounter) this.onEncounter(enemies);
  };

  private zoneTableAt(x: number, y: number): ZoneTable | null {
    for (const zt of this.zones) {
      if (!zoneAppliesTo(zt.zone, this.mode)) continue;
      if (zt.zone.rects.some(([x0, y0, x1, y1]) => x >= x0 && x <= x1 && y >= y0 && y <= y1)) return zt;
    }
    return null;
  }
}
