/**
 * Pass CG-5 (docs/CLASSIC_GAPS_PLAN.md 8): which track the field plays. The NES original picks the world map's track by vehicle
 * and every other map's by its tileset (facts §9); `assets/data/music-map.yaml` holds that table. One resolver decides:
 * the exploration scene calls `frame` on every free field frame and a track plays only when the resolved id changes,
 * so a take-off, a landing, a mode set by a restore and a load in a vehicle all switch the music. A cutscene's `music`
 * step `override`s it; the next free frame brings the field track back. While the cutscene runs the cue is held: a
 * map load of the scene's own `warp` (which resets and resolves the new map's track) does not end it, so the scene's
 * last lines keep their cue (music tranche 9, docs/MUSIC_PLAN.md 14).
 *
 * Music tranche 5 (docs/MUSIC_PLAN.md 10): the key-item fanfare. `tick` runs on every field frame, under a dialog and
 * a cutscene too: when the bag has gained a key item it plays `keyitem` once, the field's track waits while it rings,
 * and the track it interrupted comes back when it has rung out (under the dialog that is still open, if one is).
 */
import type { FieldMode } from '../../types/index.js';
import { KEY_ITEM_JINGLE, KEY_ITEM_JINGLE_MS, KeyItemWatch, type Bag } from './keyItemWatch.js';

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
  /** Play a one-shot (the key-item fanfare); a host without it plays none. */
  playOnce?: (id: string) => Promise<void> | void;
  /** The clock the fanfare is timed by, in ms (default `performance.now`). */
  now?: () => number;
  loadYaml?: <T>(path: string) => Promise<T>;
  /** Whether a cutscene runs: a cue started in one is held until it ends (a host without it holds none). */
  inScene?: () => boolean;
}

export class FieldMusic {
  private table: MusicTable | null = null;
  private last: string | null = null;
  private readonly keyItems = new KeyItemWatch();
  /** While the fanfare rings: when it ends (ms on the host's clock, else 0) and the track it interrupted. */
  private ringUntil = 0;
  private interrupted: string | null = null;
  /** The cue a running cutscene started, held over the scene's map loads. */
  private cue: string | null = null;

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
    if (this.held() || this.ringing()) return;
    const id = trackFor(this.table, mapId, mode, mapMusic);
    if (id === this.last) return;
    this.last = id;
    Promise.resolve(this.host.play(id)).catch((e) => console.error(`Music ${id} failed:`, e));
  }

  /** A cutscene's track, held while the cutscene runs; the field's comes back on the first free frame after it. */
  override(id: string): void {
    if (this.host.inScene?.()) this.cue = id;
    this.start(id);
  }

  private start(id: string): void {
    this.ringUntil = 0;
    this.last = id;
    Promise.resolve(this.host.play(id)).catch((e) => console.error(`Music ${id} failed:`, e));
  }

  /**
   * Forget the last track (after a battle or a menu played its own, or on a map load). A held cue is asked for again
   * instead: the host keeps a track that is already playing, so a warp does not restart it and a battle's end does.
   */
  reset(): void {
    const cue = this.held();
    if (!cue) this.last = null;
    else if (!this.ringing()) this.start(cue);
  }

  /** The cue a running cutscene holds, if any; the hold ends with the cutscene. */
  private held(): string | null {
    if (this.cue && !this.host.inScene?.()) this.cue = null;
    return this.cue;
  }

  /** Every field frame: the fanfare when `bag` has gained a key item; the interrupted track once it has rung out. */
  tick(bag: Bag): void {
    if (this.keyItems.gained(bag)) this.jingle();
    else if (this.ringUntil && !this.ringing() && this.interrupted) this.start(this.interrupted);
  }

  /** Play the fanfare once over whatever plays; `frame` holds the field's track back while it rings. */
  private jingle(): void {
    if (!this.host.playOnce) return;
    if (!this.ringUntil) this.interrupted = this.last;
    this.ringUntil = this.now() + KEY_ITEM_JINGLE_MS;
    this.last = KEY_ITEM_JINGLE;
    Promise.resolve(this.host.playOnce(KEY_ITEM_JINGLE)).catch((e) => console.error('Key-item fanfare failed:', e));
  }

  /** Whether the fanfare still rings; when its time is up the hold ends and the next `frame` plays the field's track. */
  private ringing(): boolean {
    if (!this.ringUntil) return false;
    if (this.now() < this.ringUntil) return true;
    this.ringUntil = 0;
    this.last = null;
    return false;
  }

  private now(): number {
    return this.host.now ? this.host.now() : performance.now();
  }
}
