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
 *
 * CS-5: M5's gusts (`fieldRulesWind.gustFrom`) drift the hero on (a cell or two a step, CS-L180), one battle roll at
 * the drift's end (`encounterFilter`); M9's cracks mark a nest cell on the first step and drop the party on the second
 * (marks clear on a new map), a `once` crack shakes, says its line and then drops at once (CS-L181).
 *
 * CS-6: M11's step counters (`fieldRulesTide.ts`): the tide and the flame timers of the map, in memory, reset on every
 * map load (D-CS6); a lever's timer `startFlag` restarts its timer and never reaches the game's flags (so it is never
 * saved); the derived flags join `has` and, through `fieldDerived`, `fieldStateOf`.
 */
import type { Container } from 'pixi.js';
import type { GameFlags } from '../../core/GameFlags.js';
import type { MapConveyor, MapData, MapNPC, MapTransition } from '../../types/index.js';
import { entranceCells, placeHerd } from '../../systems/fieldRulesHerd.js';
import type { PlayerController } from '../../entities/PlayerController.js';
import { TILE_SIZE } from '../../core/LayoutConstants.js';
import { hazardAt } from '../../systems/fieldRules.js';
import { inspectOutcome, sequenceStep, type SequenceProgress } from '../../systems/fieldRulesSites.js';
import { blinkFlags, rideAt, rideAxis } from '../../systems/fieldRulesRails.js';
import { slideFrom } from '../../systems/fieldRulesIce.js';
import { crackFlagNames, crackStep, gustFrom } from '../../systems/fieldRulesWind.js';
import { FieldDark } from './FieldDark.js';
import { FieldRide } from './FieldRide.js';
import { counterStep, derivedFlags, startFlags, startTimers } from '../../systems/fieldRulesTide.js';
import { setDerivedSource } from './fieldDerived.js';

/** The flags as a plain set (the pure rules take sets). */
const flagSet = (flags: GameFlags): Set<string> => new Set(Object.keys(flags.getAll()));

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
  /** Shake the view for `ms` (a lever's `shake`: the Deepmine's blasts). */
  shake?: (ms: number) => void;
  sayThen?: (lines: string[], done: () => void) => void;   // CS-L181: the lines, then `done` once read (then the fall)
}

export class FieldSites {
  private map: MapData | null = null;
  private progress: SequenceProgress = new Map();
  /** M7: the dark overlay of the current map (none when it has no `dark`). */
  readonly dark = new FieldDark();
  /** CS-3: the riding cart. */
  readonly cart = new FieldRide();
  private ride: { transition?: MapTransition; cart: boolean; axis: 'ew' | 'ns'; line?: MapConveyor; end?: { x: number; y: number } } | null = null;
  /** CS-5 (M9): the crack cells marked on this map (`crackKey`). */
  private marked = new Set<string>();
  private derived = new Set<string>();
  private derivedAt = -Infinity;
  private glared = new Set<string>();
  /** CS-6 (M11): the map's tide and timer counters (in memory, per map). */
  private counters = new Map<string, number>();
  private readonly now: () => number;

  private readonly herdEntries = new Map<string, number>();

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
    this.counters = new Map();
    const flags = this.flags();
    setDerivedSource(flags, map?.tide || map?.timers?.length ? () => this.stepFlags() : null);
    for (const s of map?.sequences ?? []) {                 // L26: an unsolved walk's lit stones go dark with its progress
      if (!flags.has(s.flag)) for (const f of s.stepFlags ?? []) flags.delete(f);
    }
    this.marked = new Set();
    for (const f of map ? crackFlagNames(map) : []) flags.delete(f);   // CS-5: the nest's marks are in memory only
    this.dark.setMap(map, world);
    this.cart.setMap(world, (map?.conveyors ?? []).some((c) => c.ride === 'cart'));
  }

  /** CS-3 (D-CS17): the flag view of the patches and the collision: the game's flags plus the blinks' derived ones. */
  /** CS-7 M10: the map's NPC list for this entry (the herd moved, off the entrances and the hero's cell). */
  placeHerd(map: MapData, hero: { x: number; y: number } | null): MapNPC[] {
    if (!map.npcs.some((n) => n.placements)) return map.npcs;
    const entry = this.herdEntries.get(map.id) ?? 0;
    this.herdEntries.set(map.id, entry + 1);
    return placeHerd(map.npcs, entry, [...entranceCells(map), ...(hero ? [hero] : [])]);
  }

  has(flag: string): boolean {
    if (this.flags().has(flag)) return true;
    if (this.map && (this.map.tide || this.map.timers) && this.stepFlags().has(flag)) return true;   // CS-6: M11
    if (!this.map?.blinks?.length) return false;
    const t = this.now();
    if (t - this.derivedAt >= 16 || t < this.derivedAt) { this.derived = blinkFlags(this.map, t); this.derivedAt = t; }
    return this.derived.has(flag);
  }

  /** CS-6 (M11): the flags the map's step counters derive now (the tide's, the lit flames'). */
  stepFlags(): Set<string> {
    return this.map ? derivedFlags(this.map, this.counters) : new Set();
  }

  /** The game's flags and the derived ones (what the site rules read). */
  private allFlags(): Set<string> {
    return new Set([...flagSet(this.flags()), ...this.stepFlags()]);
  }

  /** The step counters (tests, the walkthrough probe). */
  get stepCounters(): ReadonlyMap<string, number> {
    return this.counters;
  }

  /** Each field frame: the dark follows the hero's cell and the light flag; the cart follows a riding hero. */
  update(x: number, y: number): void {
    if (this.dark.visible) this.dark.update(x, y, this.allFlags());
    const p = this.deps.player?.();
    if (this.ride?.cart && p?.riding) {
      const to = p.targetTile;
      if (to.x !== p.gridX || to.y !== p.gridY) this.ride.axis = rideAxis({ x: p.gridX, y: p.gridY }, to);
      this.cart.follow({ x: p.x - TILE_SIZE / 2, y: p.y - TILE_SIZE / 2, z: p.animation.sprite.zIndex, axis: this.ride.axis });
    } else this.cart.follow(null);
  }

  clear(): void {
    setDerivedSource(this.flags(), null);
    this.dark.clear();
    this.cart.clear();
    this.map = null;
    this.ride = null;
  }

  /** The lines of the inspect cell at (x, y), after applying its lever's flags; null when there is none. */
  inspect(x: number, y: number): string[] | null {
    if (!this.map) return null;
    const flags = this.flags();
    const out = inspectOutcome(this.map, { x, y }, this.allFlags());
    if (!out) return null;
    const starts = startFlags(this.map);                          // CS-6: a timer's start flag lights it, unsaved
    this.counters = startTimers(this.map, this.counters, out.setFlags);
    for (const f of out.clearFlags) flags.delete(f);
    for (const f of out.setFlags) if (!starts.has(f)) flags.set(f);
    if (out.shake) this.deps.shake?.(out.shake);
    return out.lines;
  }

  /** A finished step onto (x, y) (from `from`): the sequences' progress, and the flag of any sequence it completes; a
   *  warden's glare; a rail ride boarded, or a slide on glare ice. Returns the lines to show (empty when none). */
  afterStep(x: number, y: number, from?: { x: number; y: number }): string[] {
    if (!this.map) return [];
    const flags = this.flags();
    const lines: string[] = [];
    if (this.map.tide || this.map.timers) this.counters = counterStep(this.map, this.counters);   // CS-6: M11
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
      return lines;
    }
    const state = { flags: flagSet(flags), items: new Set<string>(), mode: 'walking' as const, vehicles: [] };
    const push = this.map.gusts?.length ? gustFrom(this.map, { x, y }, state) : null;
    if (push && p) {                                         // CS-5 (M5): the wind drifts the hero on (CS-L180)
      this.ride = { transition: push.transition, cart: false, axis: rideAxis({ x, y }, push.cells[0]), end: push.cells[push.cells.length - 1] };
      p.ride(push.cells, 'drift', true);
      return lines;
    }
    const crack = this.map.cracks?.length ? crackStep(this.map, { x, y }, this.marked, (f) => flags.has(f)) : null;
    if (crack) {                                             // CS-5 (M9): the nest creaks, then gives way
      this.marked = crack.marked;
      for (const f of [...crack.showFlags, ...(crack.setFlags ?? [])]) flags.set(f);
      const fall = crack.fall, drop = fall ? (): void => this.deps.transition?.({ x, y, targetMap: fall.map, targetEntrance: fall.entrance }) : null;
      if (crack.shake) this.deps.shake?.(crack.shake);       // CS-L181: a floor that gives way shakes, says, then drops
      if (drop && crack.lines.length && this.deps.sayThen) this.deps.sayThen(crack.lines, drop); else { lines.push(...crack.lines); drop?.(); }
    }
    return lines;
  }

  /** CS-5: the encounter step filter: during a gust's push only its end cell rolls (once), else `base`. */
  encounterFilter(base: (x: number, y: number) => boolean): (x: number, y: number) => boolean {
    return (x, y) => {
      const end = this.ride?.end;
      return end ? end.x === x && end.y === y : base(x, y);
    };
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
