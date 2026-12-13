/**
 * Parts of the site solver's state graph (split from siteGraph.ts, TS2-4): the flag-list helpers, the arrival of a
 * transition, the start states and the per-graph cache of field states and flag sets.
 */
import type { FieldState } from '../systems/fieldRules.js';
import { derivedFlags, splitProgress } from '../systems/fieldRulesTide.js';
import { SITE_FLAG } from '../core/GameFlags.js';
import type { MapData, MapTransition } from '../types/index.js';
import type { SiteSolverInput, SiteState } from './siteGraph.js';

/** Whether a flag list is sorted (as `Array.prototype.sort` orders strings) with no repeats. */
export function sortedUnique(a: readonly string[]): boolean {
  for (let i = 1; i < a.length; i++) if (!(a[i - 1] < a[i])) return false;
  return true;
}

/** The arrival cell of a transition into one of the site's maps, or null. */
export function arrival(maps: ReadonlyMap<string, MapData>, t: MapTransition): { map: string; x: number; y: number } | null {
  const m = maps.get(t.targetMap);
  if (!m) return null;
  if (t.targetEntrance !== undefined) {
    const e = m.entrances?.[t.targetEntrance];
    return e ? { map: m.id, x: e[0], y: e[1] } : null;
  }
  return { map: m.id, x: t.targetX, y: t.targetY };
}

/** The start states: each door's arrival in the site, with its `reachNeeds`. */
export function doorStarts(input: SiteSolverInput): Array<{ door: string; state: SiteState | null }> {
  return input.site.doors.map((d) => {
    const m = input.maps.get(d.target);
    const e = m?.entrances?.[d.targetEntrance];
    const flags = [...new Set((d.reachNeeds ?? []).filter((f) => SITE_FLAG.test(f)))].sort();
    return { door: `${d.map}:${d.entrance}`, state: e ? { map: d.target, x: e[0], y: e[1], flags, progress: [] } : null };
  });
}

/** CS-6 (M11): a progress list from the sequences' entries and the counters (sorted, zeros dropped). */
export function progressOf(seq: ReadonlyMap<string, number>, counters: ReadonlyMap<string, number>): [string, number][] {
  if (!seq.size && !counters.size) return [];   // TS2-4: the common case, no sequence or counter running
  return [...seq.entries(), ...counters.entries()].filter(([, v]) => v > 0).sort();
}

/** TS2-4: one graph's field states and flag sets by their flag lists (the rules only read them), built once per list. */
export class SiteStateCache {
  constructor(private readonly input: SiteSolverInput) {}

  private readonly fieldStates = new Map<string, FieldState>();
  private readonly flagSets = new Map<string, ReadonlySet<string>>();
  private items: ReadonlySet<string> | null = null;

  fieldState(s: SiteState): FieldState {
    const map = this.input.maps.get(s.map);
    const derived = map?.tide || map?.timers ? derivedFlags(map, splitProgress(s.progress).counters, this.input.forbid) : [];
    const key = `${s.flags.join(',')}|${[...derived].join(',')}`;
    let fs = this.fieldStates.get(key);
    if (!fs) {
      this.items ??= new Set(this.input.items);
      fs = { flags: new Set([...this.input.flags, ...s.flags, ...derived]), items: this.items as Set<string>, mode: 'walking', vehicles: [] };
      this.fieldStates.set(key, fs);
    }
    return fs;
  }

  /** The start flags and `flags` as one set (TS2-4: built once per list). */
  withStart(flags: readonly string[]): ReadonlySet<string> {
    const key = flags.join(',');
    let out = this.flagSets.get(key);
    if (!out) this.flagSets.set(key, out = new Set([...this.input.flags, ...flags]));
    return out;
  }
}
