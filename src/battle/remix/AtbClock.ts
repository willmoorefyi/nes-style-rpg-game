/**
 * The Remix battle's clock (docs/REMIX_ATB_CORE_PLAN.md 1.1): one gauge per combatant, filled in battle seconds.
 *
 * The battle has one scale, `busy / (meanStage x the paces of the combatants in play)`, read fresh on every step, so
 * a battle keeps its tempo as it thins out. A gauge fills in `1 / (pace x scale)` seconds, clamped; Haste and Slow
 * multiply the combatant's own rate after that and never enter the sum. Pure: no rendering, no random draw.
 */
import type { AtbRules } from '../../types/remix.js';

export interface ClockUnit {
  id: string;
  pace: number;
  /** In play: alive and not stone. A unit out of play neither fills nor counts in the scale. */
  active: () => boolean;
}

export type Speed = 'haste' | 'slow';
/** A fill that is not the unit's usual one (step B2): a factor on its fill (a weapon's recovery), or another pace
 *  altogether (a gun's reload). It holds until the gauge is next emptied. */
export interface NextFill { factor?: number; pace?: number; /** The gauge starts at this share of a fill (Defend, 0.25). */ start?: number }
export const FULL = 100;
const EPSILON = 1e-6;

export class AtbClock {
  private readonly gauges = new Map<string, number>();
  private readonly speeds = new Map<string, { kind: Speed; until: number }>();
  private readonly held = new Set<string>();
  private readonly nexts = new Map<string, NextFill>();
  private now = 0;

  constructor(private readonly rules: AtbRules, private readonly units: readonly ClockUnit[]) {
    for (const u of units) this.gauges.set(u.id, 0);
  }

  /** Battle seconds so far. */
  get time(): number { return this.now; }

  /** The battle's scale now. */
  scale(): number {
    const sum = this.units.reduce((s, u) => s + (u.active() ? u.pace : 0), 0);
    return sum > 0 ? this.rules.busy / (this.rules.meanStage * sum) : 0;
  }

  /** Seconds an empty gauge of `id` takes to fill now (Infinity out of play). */
  fillSeconds(id: string): number {
    const unit = this.units.find((u) => u.id === id);
    const scale = this.scale();
    if (!unit || !unit.active() || scale <= 0) return Infinity;
    const { min, max } = this.rules.fill;
    const next = this.nexts.get(id);
    const base = Math.min(max, Math.max(min, (next?.factor ?? 1) / ((next?.pace ?? unit.pace) * scale)));
    const speed = this.speeds.get(id);
    return base / (speed ? this.rules[speed.kind].rate : 1);
  }

  /** Advance battle time: every unit in play and not held fills; Haste and Slow run out. */
  advance(dt: number): void {
    if (dt <= 0) return;
    for (const u of this.units) {
      if (!u.active() || this.held.has(u.id)) continue;
      const next = (this.gauges.get(u.id) ?? 0) + (FULL * dt) / this.fillSeconds(u.id);
      this.gauges.set(u.id, next > FULL - EPSILON ? FULL : next);
    }
    this.now += dt;
    for (const [id, s] of this.speeds) if (s.until <= this.now + EPSILON) this.speeds.delete(id);
  }

  gauge(id: string): number { return this.gauges.get(id) ?? 0; }
  isFull(id: string): boolean { return this.gauge(id) >= FULL; }
  /** Empty the gauge (an action ended, or the combatant fell); `next`: the fill that follows is not the usual one. */
  reset(id: string, next?: NextFill): void {
    this.gauges.set(id, FULL * Math.min(1, Math.max(0, next?.start ?? 0)));
    if (next) this.nexts.set(id, next); else this.nexts.delete(id);
  }
  /** Take `points` (of 100) off the gauge (a stagger). The gauge may go under empty: the points are owed, so a stagger
   *  costs the same whenever it lands (floored at empty, one that landed just after the target's turn cost nothing). */
  take(id: string, points: number): void { this.gauges.set(id, this.gauge(id) - points); }
  /** Set the gauge to a share of a fill, 0 to 1 (the opening). */
  set(id: string, share: number): void { this.gauges.set(id, FULL * Math.min(1, Math.max(0, share))); }
  /** A held gauge does not fill (the enemies of a first strike). */
  hold(id: string, on: boolean): void { if (on) this.held.add(id); else this.held.delete(id); }
  isHeld(id: string): boolean { return this.held.has(id); }

  /** Haste or Slow on `id`: the other one is taken off instead (they cancel); the same one starts its time again. */
  setSpeed(id: string, kind: Speed): 'set' | 'cancelled' {
    const has = this.speeds.get(id);
    if (has && has.kind !== kind) { this.speeds.delete(id); return 'cancelled'; }
    this.speeds.set(id, { kind, until: this.now + this.rules[kind].seconds });
    return 'set';
  }
  speedOf(id: string): Speed | null { return this.speeds.get(id)?.kind ?? null; }
  /** Take Haste or Slow off (the combatant fell). */
  clearSpeed(id: string): void { this.speeds.delete(id); }

  /** Seconds until the next gauge in play fills or a Haste or Slow runs out (Infinity when nothing will): the headless jump. */
  untilNext(): number {
    let best = Infinity;
    for (const u of this.units) {
      if (!u.active() || this.held.has(u.id) || this.isFull(u.id)) continue;
      best = Math.min(best, ((FULL - this.gauge(u.id)) / FULL) * this.fillSeconds(u.id));
    }
    for (const s of this.speeds.values()) best = Math.min(best, s.until - this.now);
    return best;
  }
}
