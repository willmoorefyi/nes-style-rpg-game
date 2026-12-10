/**
 * CS-6 (docs/CLASSIC_SITES_PLAN.md 3.1 M11): derived flags counted by steps, pure (no PixiJS). The scene
 * (`FieldSites.ts`) and the site solver (`src/sites/siteGraph.ts`) call the same functions; the progression verifier
 * never reaches them (site maps are skipped, plan 4.1).
 *
 * The counters belong to one map and live in memory (D-CS6): a map load and a save load start them afresh, so the
 * tide is low and every flame out on arrival. They are a `ReadonlyMap<string, number>` keyed `#tide` (the steps
 * taken on the map, mod twice the period) and `#timer:<id>` (the steps a lit flame has left; absent when out), so
 * the solver keeps them in its state's progress list beside the sequences'.
 *
 * - `MapData.tide {period, highFlag}`: `highFlag` is held while `floor(steps / period)` is odd.
 * - `MapData.timers [{id, startFlag, litFlag, steps}]`: a lever's `startFlag` is never a game flag: setting it
 *   (re)starts its timer (`startTimers`), always, even while lit, so the brazier relights. `litFlag` is held while
 *   fewer than `steps` steps have passed since.
 */
import type { MapData } from '../types/index.js';

export type Counters = ReadonlyMap<string, number>;
export const TIDE = '#tide';
export const timerKey = (id: string): string => `#timer:${id}`;
export const isCounterKey = (k: string): boolean => k.startsWith('#');

type TideMap = Pick<MapData, 'tide' | 'timers'>;

/** The derived flags of a map now. `forbid` (the solver's probes) holds flags that never appear. */
export function derivedFlags(map: TideMap, counters: Counters, forbid?: ReadonlySet<string>): Set<string> {
  const out = new Set<string>();
  const t = map.tide;
  if (t && Math.floor((counters.get(TIDE) ?? 0) / t.period) % 2 === 1) out.add(t.highFlag);
  for (const m of map.timers ?? []) {
    if ((counters.get(timerKey(m.id)) ?? 0) > 0) out.add(m.litFlag);
  }
  if (forbid) for (const f of forbid) out.delete(f);
  return out;
}

/** The counters after one finished step on the map: the tide turns on, every lit flame burns one step down. */
export function counterStep(map: TideMap, counters: Counters): Map<string, number> {
  const out = new Map(counters);
  if (map.tide) out.set(TIDE, ((counters.get(TIDE) ?? 0) + 1) % (2 * map.tide.period));
  for (const m of map.timers ?? []) {
    const k = timerKey(m.id);
    const left = (counters.get(k) ?? 0) - 1;
    if (left > 0) out.set(k, left); else out.delete(k);
  }
  if (out.get(TIDE) === 0) out.delete(TIDE);
  return out;
}

/** The timers' start flags (the flags a lever sets that go to the counters, never to the game's flags). */
export function startFlags(map: TideMap): Set<string> {
  return new Set((map.timers ?? []).map((t) => t.startFlag));
}

/** Every flag a map derives (the tide's and the timers' lit flags), and the start flags. */
export function derivedFlagNames(map: TideMap): string[] {
  return [...(map.tide ? [map.tide.highFlag] : []), ...(map.timers ?? []).flatMap((t) => [t.litFlag, t.startFlag])];
}

/** The counters after a lever sets `flags`: every timer whose start flag is among them restarts at its full burn. */
export function startTimers(map: TideMap, counters: Counters, flags: Iterable<string>): Map<string, number> {
  const out = new Map(counters);
  const set = new Set(flags);
  for (const m of map.timers ?? []) if (set.has(m.startFlag)) out.set(timerKey(m.id), m.steps);
  return out;
}

/** Splits a progress list into the sequences' entries and the counters. */
export function splitProgress(progress: ReadonlyArray<[string, number]>): { seq: Map<string, number>; counters: Map<string, number> } {
  const seq = new Map<string, number>();
  const counters = new Map<string, number>();
  for (const [k, v] of progress) (isCounterKey(k) ? counters : seq).set(k, v);
  return { seq, counters };
}
