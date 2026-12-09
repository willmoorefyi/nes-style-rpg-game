/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 3.1, 3.3): the scene side of the site mechanics built so far. M2: confirming
 * at an inspect cell applies its lever's flags (`fieldRulesSites.inspectOutcome`) to the game flags, so a patch on
 * that flag repaints and changes the collision at once (the patch overlay and `CollisionMap` read the flags live).
 * M3: each finished step advances the map's sequences; their progress lives here, in memory, and resets on every map
 * load (D-CS6). M7 (CS-2): the dark halls' overlay (`FieldDark`), redrawn as the hero moves.
 *
 * CS-3 (CS-3-M): M5's rail rides (`fieldRulesRails.rideAt`: a step onto a parked cart boards it, the hero rolls the
 * line with input held, the cart drawn with him, `FieldRide`; a transition on the line is taken at its end), and the
 * wardens' blinks on real time: their derived flags (`has`, the one flag view the patches and the collision read,
 * D-CS17) and the glare's damage on a step while a warden's eyes are open (a flagged hazard).
 *
 * CS-4: M5's glare ice (`fieldRulesIce.slideFrom`): a step from `from` that ends on a slick cell slides the hero on,
 * as a ride without a cart (input held, the facing pose); a transition on the way is taken at the slide's end.
 */
import type { Container } from 'pixi.js';
import type { GameFlags } from '../../core/GameFlags.js';
import type { MapConveyor, MapData, MapTransition } from '../../types/index.js';
import type { PlayerController } from '../../entities/PlayerController.js';
import { TILE_SIZE } from '../../core/LayoutConstants.js';
import { hazardAt } from '../../systems/fieldRules.js';
import { inspectOutcome, sequenceStep, type SequenceProgress } from '../../systems/fieldRulesSites.js';
import { blinkFlags, rideAt, rideAxis } from '../../systems/fieldRulesRails.js';
import { slideFrom } from '../../systems/fieldRulesIce.js';
import { FieldDark } from './FieldDark.js';
import { FieldRide } from './FieldRide.js';

/** The flags as a plain set (the pure rules take sets). */
function flagSet(flags: GameFlags): Set<string> {
  return new Set(Object.keys(flags.getAll()));
}

/** What the scene lends the site mechanics (all optional: the tests build FieldSites with flags only). */
export interface FieldSitesDeps {
  player?: () => PlayerController | null;
  /** A ride's transition, taken when the ride ends (the incline). */
  transition?: (t: MapTransition) => void;
  /** A warden's glare: `damage` HP from every living member (never below 1), with a flash. */
  hurt?: (damage: number) => void;
  /** Real time in ms (the blinks' clock). */
  now?: () => number;
  /** A line to show (a ride's `text` at its end: the chute's push back). */
  say?: (lines: string[]) => void;
}

export class FieldSites {
  private map: MapData | null = null;
  private progress: SequenceProgress = new Map();
  /** M7: the dark overlay of the current map (none when it has no `dark`). */
  readonly dark = new FieldDark();
  /** CS-3: the riding cart. */
  readonly cart = new FieldRide();
  private ride: { transition?: MapTransition; cart: boolean; axis: 'ew' | 'ns'; line?: MapConveyor } | null = null;
  private derived = new Set<string>();
  private derivedAt = -Infinity;
  private glared = new Set<string>();
  private readonly now: () => number;

  constructor(private readonly flags: () => GameFlags, private readonly deps: FieldSitesDeps = {}) {
    this.now = deps.now ?? (() => (typeof performance !== 'undefined' ? performance.now() : Date.now()));
  }

  /** A new map: no sequence has been started on it; its dark (if any) is drawn in `world`. */
  setMap(map: MapData | null, world: Container | null = null): void {
    this.map = map;
    this.progress = new Map();
    this.ride = null;
    this.glared = new Set();
    this.derivedAt = -Infinity;
    const flags = this.flags();
    for (const s of map?.sequences ?? []) {                 // L26: an unsolved walk's lit stones go dark with its progress
      if (!flags.has(s.flag)) for (const f of s.stepFlags ?? []) flags.delete(f);
    }
    this.dark.setMap(map, world);
    this.cart.setMap(world, (map?.conveyors ?? []).some((c) => c.ride === 'cart'));
  }

  /** CS-3 (D-CS17): the flag view of the patches and the collision: the game's flags plus the blinks' derived ones. */
  has(flag: string): boolean {
    if (this.flags().has(flag)) return true;
    if (!this.map?.blinks?.length) return false;
    const t = this.now();
    if (t - this.derivedAt >= 16 || t < this.derivedAt) { this.derived = blinkFlags(this.map, t); this.derivedAt = t; }
    return this.derived.has(flag);
  }

  /** Each field frame: the dark follows the hero's cell and the light flag; the cart follows a riding hero. */
  update(x: number, y: number): void {
    if (this.dark.visible) this.dark.update(x, y, flagSet(this.flags()));
    const p = this.deps.player?.();
    if (this.ride?.cart && p?.riding) {
      const to = p.targetTile;
      if (to.x !== p.gridX || to.y !== p.gridY) this.ride.axis = rideAxis({ x: p.gridX, y: p.gridY }, to);
      this.cart.follow({ x: p.x - TILE_SIZE / 2, y: p.y - TILE_SIZE / 2, z: p.animation.sprite.zIndex, axis: this.ride.axis });
    } else this.cart.follow(null);
  }

  clear(): void {
    this.dark.clear();
    this.cart.clear();
    this.map = null;
    this.ride = null;
  }

  /** The lines of the inspect cell at (x, y), after applying its lever's flags; null when there is none. */
  inspect(x: number, y: number): string[] | null {
    if (!this.map) return null;
    const flags = this.flags();
    const out = inspectOutcome(this.map, { x, y }, flagSet(flags));
    if (!out) return null;
    for (const f of out.clearFlags) flags.delete(f);
    for (const f of out.setFlags) flags.set(f);
    return out.lines;
  }

  /** A finished step onto (x, y) (from `from`): the sequences' progress, and the flag of any sequence it completes; a
   *  warden's glare; a rail ride boarded, or a slide on glare ice. Returns the lines to show (empty when none). */
  afterStep(x: number, y: number, from?: { x: number; y: number }): string[] {
    if (!this.map) return [];
    const flags = this.flags();
    const lines: string[] = [];
    if (this.map.sequences?.length) {
      const r = sequenceStep(this.map, this.progress, { x, y }, flagSet(flags));
      this.progress = r.progress;
      for (const f of r.hideFlags) flags.delete(f);
      for (const f of [...r.setFlags, ...r.showFlags]) flags.set(f);
      lines.push(...r.lines);
    }
    const open = new Set((this.map.blinks ?? []).map((b) => b.flag).filter((f) => this.has(f)));
    const glare = open.size ? hazardAt(this.map, { x, y }, open) : null;
    if (glare?.requiredFlag) {
      this.deps.hurt?.(glare.damage);
      const b = this.map.blinks?.find((k) => k.flag === glare.requiredFlag);
      if (b?.text && !this.glared.has(b.flag)) { this.glared.add(b.flag); lines.push(...b.text); }
    }
    const ride = this.map.conveyors?.length ? rideAt(this.map, { x, y }, flagSet(flags)) : null;
    const p = this.deps.player?.();
    if (ride && p) {
      this.ride = { transition: ride.transition, cart: ride.line.ride === 'cart', axis: rideAxis({ x, y }, ride.cells[0]), line: ride.line };
      p.ride(ride.cells, ride.line.ride === 'slide' ? 'slide' : 'cart', ride.line.keepFacing ?? false);
      return lines;
    }
    const slide = from && this.map.slick?.length
      ? slideFrom(this.map, from, { x, y }, { flags: flagSet(flags), items: new Set(), mode: 'walking', vehicles: [] }) : null;
    if (slide && p) {
      this.ride = { transition: slide.transition, cart: false, axis: rideAxis({ x, y }, slide.cells[0]) };
      p.ride(slide.cells, 'slide', true);
    }
    return lines;
  }

  /** At the end of a step: true when it was a ride's last cell (the scene skips its own step rules; a ride's
   *  transition is taken here). */
  rideDone(): boolean {
    const r = this.ride;
    if (!r) return false;
    this.ride = null;
    this.cart.follow(null);
    if (r.transition) this.deps.transition?.(r.transition);
    if (r.line?.text && !this.glared.has(`line:${r.line.id}`)) { this.glared.add(`line:${r.line.id}`); this.deps.say?.(r.line.text); }
    return true;
  }

  /** Whether a ride is under way (tests, the walkthrough probe). */
  get riding(): boolean {
    return this.ride !== null;
  }

  /** The in-memory progress (tests). */
  get sequenceProgress(): SequenceProgress {
    return this.progress;
  }
}
