/**
 * Step B4 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 4): a hero of the rear stands further from the enemies. The battle's start
 * places every sprite in its row at once (`sync()`). A Row command walks the hero between the rows (ruling R6 of
 * 2026-12-24, section 15): `sync(true)` when the action is presented starts a walk of ROW_WALK_FRAMES, `update` moves
 * the sprite along it on its walk keys (one pass of the cycle, so the feet alternate) and ends it at exactly the
 * row's offset, in the battle's own pose. The hero keeps facing the enemies (a step back, not a turn). A hero hit on
 * the way shows the battle's pose (hurt, a kneel, down) and still arrives. The direction comes from the two offsets,
 * so a formation that swaps the rows walks the right way.
 */
import type { Container } from 'pixi.js';
import { partyId } from '../../../battle/battleIds.js';
import type { BattleRows } from '../../../battle/remix/remixRows.js';
import type { BattleDisplayManager } from '../BattleDisplayManager.js';
import { walkFrames } from '../weapon/heroCycles.js';

/** How far right of its slot a rear hero stands. */
export const REAR_DX = 96;
/** Frames (60 fps) the walk between the rows takes: about a quarter of a second, inside the Row action's stage time. */
export const ROW_WALK_FRAMES = 16;

/** What the view moves and how it shows a walk key. */
export interface RowViewHost {
  sprites(): readonly Container[];
  /** The walk keys of hero i's sheet, in order (null: a sheet without them; the hero slides in its pose). */
  walk?(i: number): readonly string[] | null;
  /** Show walk key `frame` on hero i; null gives the pose back to the battle. */
  frame?(i: number, frame: string | null): void;
}

interface Walk { from: number; to: number; t: number; keys: readonly string[] | null }

export class RemixRowView {
  /** The offset each sprite carries now (mid-walk: part of the way). */
  private readonly applied: number[] = [];
  private readonly walks = new Map<number, Walk>();
  private readonly host: RowViewHost;

  constructor(private readonly rows: BattleRows, host: RowViewHost | (() => readonly Container[])) {
    this.host = typeof host === 'function' ? { sprites: host } : host;
  }

  /** True while a hero walks between the rows. */
  get walking(): boolean { return this.walks.size > 0; }

  /** Every hero's sprite goes to the row it fights from: at once, or (`walk`) on foot when the row changed. */
  sync(walk = false): void {
    this.host.sprites().forEach((_, i) => {
      const want = this.rows.hero(partyId(i)) === 'rear' ? REAR_DX : 0;
      const now = this.walks.get(i);
      if ((now ? now.to : this.applied[i] ?? 0) === want) return;
      if (walk) {
        const keys = this.host.walk?.(i) ?? null;
        this.walks.set(i, { from: this.applied[i] ?? 0, to: want, t: 0, keys });
        if (keys?.length) this.host.frame?.(i, keys[0]);
      }
      else { this.end(i); this.offset(i, want); }
    });
  }

  /** Advance the walks by `dt` frames. */
  update(dt: number): void {
    for (const [i, w] of this.walks) {
      w.t += dt;
      if (w.t >= ROW_WALK_FRAMES) { this.offset(i, w.to); this.end(i); continue; }
      const k = w.t / ROW_WALK_FRAMES;
      this.offset(i, Math.round(w.from + (w.to - w.from) * k));
      if (w.keys?.length) this.host.frame?.(i, w.keys[Math.min(w.keys.length - 1, Math.floor(k * w.keys.length))]);
    }
  }

  /** A sprite was replaced (its art arrived): the new one takes the old one's place, mid-walk too. */
  swapped(next: Container): void {
    const i = this.host.sprites().indexOf(next);
    if (i < 0) return;
    next.x += this.applied[i] ?? 0;
    const w = this.walks.get(i);
    if (w) w.keys = this.host.walk?.(i) ?? null;   // the art's walk keys
  }

  private offset(i: number, want: number): void {
    const sprite = this.host.sprites()[i];
    if (sprite) sprite.x += want - (this.applied[i] ?? 0);
    this.applied[i] = want;
  }

  private end(i: number): void {
    if (this.walks.delete(i)) this.host.frame?.(i, null);
  }
}

/** The battle display as the row view's host: the walk keys of a redrawn sheet, shown over an idle pose only (a hero
 *  hit, kneeling or down on the way keeps the battle's pose). */
export function rowViewHost(display: BattleDisplayManager): RowViewHost {
  const mine = new Set<number>();
  const clear = (i: number): void => {
    if (!mine.delete(i)) return;
    display.party.frameOverride.delete(i);
    display.party.animOverride.delete(i);
  };
  return {
    sprites: () => display.partySprites,
    walk: (i) => walkFrames(display.party.heroPoses(i) ?? []),
    frame: (i, frame) => {
      const pose = display.partyPose(i);
      const free = mine.has(i) || !display.party.frameOverride.has(i);   // a preview's own frame is left alone
      if (!frame || !free || (pose !== 'ready' && pose !== 'idle_b')) return clear(i);
      mine.add(i);
      display.party.frameOverride.set(i, frame);
      display.party.animOverride.set(i, 'walk');
    },
  };
}
