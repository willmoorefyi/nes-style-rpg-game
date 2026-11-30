/**
 * Pass CG-5 (docs/CLASSIC_GAPS_PLAN.md 8): which track the field plays. NES FF1 picks the world map's track by vehicle
 * and every other map's by its tileset (facts §9); `assets/data/music-map.yaml` holds that table. One resolver decides:
 * the exploration scene calls `frame` on every free field frame and a track plays only when the resolved id changes,
 * so a take-off, a landing, a mode set by a restore and a load in a vehicle all switch the music. A cutscene's `music`
 * step `override`s it; the next free frame brings the field track back.
 */
import type { FieldMode } from '../../types/index.js';

export interface MusicTable {
  vehicles: Partial<Record<FieldMode, string>>;
  maps: Array<{ glob: string; track: string }>;
}

const WORLD = 'overworld';
const globRe = (g: string): RegExp => new RegExp(`^${g.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*')}$`);

/** The track for a map in a mode: the world map by vehicle, else the table's first glob, else the map's own. */
export function trackFor(table: MusicTable | null, mapId: string | null, mode: FieldMode, mapMusic?: string): string {
  if (table && mapId === WORLD) return table.vehicles[mode] ?? mapMusic ?? WORLD;
  const row = table && mapId ? table.maps.find((r) => globRe(r.glob).test(mapId)) : undefined;
  return row?.track ?? mapMusic ?? WORLD;
}

export interface FieldMusicHost {
  play(id: string): Promise<void> | void;
  loadYaml?: <T>(path: string) => Promise<T>;
}

export class FieldMusic {
  private table: MusicTable | null = null;
  private last: string | null = null;

  constructor(private readonly host: FieldMusicHost) {}

  /** Load the table once (a host without a loader, e.g. a unit-test mock, plays each map's own track). */
  async init(): Promise<void> {
    if (this.table || !this.host.loadYaml) return;
    try {
      this.table = await this.host.loadYaml<MusicTable>('assets/data/music-map.yaml');
    } catch (e) {
      console.error('Field music table failed to load; each map plays its own track:', e);
    }
  }

  /** Play the resolved track if it is not the one playing. */
  frame(mapId: string | null, mode: FieldMode, mapMusic?: string): void {
    const id = trackFor(this.table, mapId, mode, mapMusic);
    if (id === this.last) return;
    this.last = id;
    Promise.resolve(this.host.play(id)).catch((e) => console.error(`Music ${id} failed:`, e));
  }

  /** A cutscene's track; the field's comes back on the next free frame. */
  override(id: string): void {
    this.last = id;
    Promise.resolve(this.host.play(id)).catch((e) => console.error(`Music ${id} failed:`, e));
  }

  /** Forget the last track (after a battle or a menu played its own). */
  reset(): void {
    this.last = null;
  }
}
