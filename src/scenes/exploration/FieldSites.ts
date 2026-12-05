/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 3.1, 3.3): the scene side of the site mechanics built so far. M2: confirming
 * at an inspect cell applies its lever's flags (`fieldRulesSites.inspectOutcome`) to the game flags, so a patch on
 * that flag repaints and changes the collision at once (the patch overlay and `CollisionMap` read the flags live).
 * M3: each finished step advances the map's sequences; their progress lives here, in memory, and resets on every map
 * load (D-CS6). Later waves add their per-map counters here (M11's derived flags).
 */
import type { GameFlags } from '../../core/GameFlags.js';
import type { MapData } from '../../types/index.js';
import { inspectOutcome, sequenceStep, type SequenceProgress } from '../../systems/fieldRulesSites.js';

/** The flags as a plain set (the pure rules take sets). */
function flagSet(flags: GameFlags): Set<string> {
  return new Set(Object.keys(flags.getAll()));
}

export class FieldSites {
  private map: MapData | null = null;
  private progress: SequenceProgress = new Map();

  constructor(private readonly flags: () => GameFlags) {}

  /** A new map: no sequence has been started on it. */
  setMap(map: MapData | null): void {
    this.map = map;
    this.progress = new Map();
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

  /** A finished step onto (x, y): the sequences' progress, and the flag of any sequence it completes; returns the
   *  lines to show (empty when nothing completed). */
  afterStep(x: number, y: number): string[] {
    if (!this.map?.sequences?.length) return [];
    const flags = this.flags();
    const r = sequenceStep(this.map, this.progress, { x, y }, flagSet(flags));
    this.progress = r.progress;
    for (const f of r.setFlags) flags.set(f);
    return r.lines;
  }

  /** The in-memory progress (tests). */
  get sequenceProgress(): SequenceProgress {
    return this.progress;
  }
}
