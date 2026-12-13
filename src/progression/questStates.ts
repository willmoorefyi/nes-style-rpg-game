/**
 * The search state's helpers (docs/QUEST_PLAN.md 5.1): stage markers, what a state holds, the relevance filter,
 * built stages' completion and the exact application of an event's effects. A stage's completion is kept in the flag
 * set as the marker `@<stage id>`. Pure functions, no runtime imports.
 */
import type { FieldState } from '../systems/fieldRules.js';
import type { QuestNeeds, VehicleState } from '../types/index.js';
import type { QuestPlace, QuestState } from './questTypes.js';
import type { QuestWorld } from './questData.js';
import type { QuestEffects } from './questEvents.js';
import type { QuestCatalog } from './questCatalog.js';

export const STAGE_MARK = '@';

export const stageMark = (id: string): string => `${STAGE_MARK}${id}`;

export function fieldStateOf(state: QuestState): FieldState {
  return { flags: state.flags, items: state.items, mode: state.place.mode, vehicles: state.vehicles };
}

export function stageDone(state: QuestState, id: string): boolean {
  return state.flags.has(stageMark(id));
}

/** Whether the state holds a vehicle of `type` (parked anywhere, or the party rides it). */
export function hasVehicle(state: QuestState, type: string): boolean {
  return state.place.mode === type || state.vehicles.some((v) => v.type === type);
}

export function needsHeld(state: QuestState, n: QuestNeeds): boolean {
  return n.flags.every((f) => state.flags.has(f)) && n.items.every((i) => state.items.has(i))
    && n.vehicles.every((v) => hasVehicle(state, v));
}

export interface WithheldGrants {
  flags: ReadonlySet<string>;
  items: ReadonlySet<string>;
  vehicles: ReadonlySet<string>;
}

export function withheld(n?: Partial<QuestNeeds>): WithheldGrants {
  return { flags: new Set(n?.flags ?? []), items: new Set(n?.items ?? []), vehicles: new Set(n?.vehicles ?? []) };
}

/** Effects reduced to state: key items and relevant flags only (markers kept), withheld grants removed. */
export function relevantEffects(world: QuestWorld, cat: QuestCatalog, eff: QuestEffects,
  withhold?: WithheldGrants): QuestEffects {
  const keepFlag = (f: string): boolean => (f.startsWith(STAGE_MARK) || cat.relevantFlags.has(f))
    && !withhold?.flags.has(f);
  const keepItem = (i: string): boolean => world.keyItems.has(i) && !withhold?.items.has(i);
  return {
    ...eff,
    flags: eff.flags.filter(keepFlag),
    items: eff.items.filter(keepItem),
    takes: eff.takes.filter((i) => world.keyItems.has(i)),
    vehicles: eff.vehicles.filter((v) => !withhold?.vehicles.has(v.type)),
  };
}

/** The flag noting that a built stage's grants have all held at once while an `after` stage was not yet done. */
export const grantsSeenMark = (id: string): string => `${stageMark(id)}~`;

/** Built stages whose `after` stages are done and whose grants hold, or have held, get their marker (a fixpoint).
 *  Returns the marker flags added (and the grants-seen notes). A built stage that grants nothing is done once the
 *  party stands on one of its maps. Grants held before the `after` stages are done are noted (`grantsSeenMark`): a
 *  stage done out of order (the Marsh Cave before the Elfheim visit) whose item is later taken (the crown, by Astos)
 *  is still done once the visit is made. */
export function closeMarkers(world: QuestWorld, state: QuestState, flags: Set<string>,
  onMap: (glob: string) => boolean): string[] {
  const added: string[] = [];
  const view: QuestState = { ...state, flags };
  let changed = true;
  while (changed) {
    changed = false;
    for (const s of world.quest.stages) {
      if (s.status !== 'built' || flags.has(markOf(s.id))) continue;
      const g = s.grants;
      const emptyGrants = g.flags.length + g.items.length + g.vehicles.length === 0;
      const seen = seenOf(s.id);
      if (!s.after.every((a) => flags.has(markOf(a)))) {
        if (!emptyGrants && !flags.has(seen) && needsHeld(view, g)) {
          flags.add(seen);
          added.push(seen);
        }
        continue;
      }
      const ok = emptyGrants ? (s.maps.length === 0 || s.maps.some(onMap)) : needsHeld(view, g) || flags.has(seen);
      if (!ok) continue;
      flags.delete(seen); // done: the note is spent (states that reached the marker either way are one state)
      flags.add(markOf(s.id));
      added.push(markOf(s.id));
      changed = true;
    }
  }
  return added;
}

/** closeMarkers on a copy of `state.flags`, made only when a marker or note is added (TS2-3: settle runs on every
 *  edge of the search, and most add nothing). Returns the flags (the state's own set when nothing was added). */
export function closeMarkersCopy(world: QuestWorld, state: QuestState, onMap: (glob: string) => boolean):
  { flags: ReadonlySet<string>; added: string[] } {
  if (!markersWouldChange(world, state, state.flags, onMap)) return { flags: state.flags, added: [] };
  const flags = new Set(state.flags);
  return { flags, added: closeMarkers(world, state, flags, onMap) };
}

/** Whether closeMarkers' first pass would add anything (it adds only in its first pass when the first adds nothing). */
function markersWouldChange(world: QuestWorld, state: QuestState, flags: ReadonlySet<string>,
  onMap: (glob: string) => boolean): boolean {
  const view: QuestState = { ...state, flags: flags as Set<string> };
  for (const s of world.quest.stages) {
    if (s.status !== 'built' || flags.has(markOf(s.id))) continue;
    const g = s.grants;
    const emptyGrants = g.flags.length + g.items.length + g.vehicles.length === 0;
    const seen = seenOf(s.id);
    if (!s.after.every((a) => flags.has(markOf(a)))) {
      if (!emptyGrants && !flags.has(seen) && needsHeld(view, g)) return true;
      continue;
    }
    const ok = emptyGrants ? (s.maps.length === 0 || s.maps.some(onMap)) : needsHeld(view, g) || flags.has(seen);
    if (ok) return true;
  }
  return false;
}

/** TS2-3: stageMark / grantsSeenMark of a stage id, built once per id (closeMarkers runs on every edge of the search). */
const MARKS = new Map<string, string>();
const SEENS = new Map<string, string>();
function markOf(id: string): string {
  let m = MARKS.get(id);
  if (m === undefined) MARKS.set(id, m = stageMark(id));
  return m;
}
function seenOf(id: string): string {
  let m = SEENS.get(id);
  if (m === undefined) SEENS.set(id, m = grantsSeenMark(id));
  return m;
}

export const vehicleKey = (v: VehicleState): string => `${v.type}:${v.map}:${v.x},${v.y}`;

export function sortedKey(s: ReadonlySet<string>): string {
  return [...s].sort().join(',');
}

/** Process-wide ids of the names a state key holds (NW-5: the compact key; only equality of keys matters), one map
 *  per namespace (TS2-3: no `${ns}${name}` string per lookup) and one counter, so each id is what it was. */
const NAME_IDS = new Map<string, Map<string, number>>();
let nextNameId = 0;

/** A set of names as a bitset string (16 bits per char): a short, order-free key for the exact search. */
export function bitKey(s: ReadonlySet<string>, ns: string): string {
  let ids = NAME_IDS.get(ns);
  if (!ids) NAME_IDS.set(ns, ids = new Map());
  const words: number[] = [];
  for (const name of s) {
    let id = ids.get(name);
    if (id === undefined) ids.set(name, id = nextNameId++);
    const w = id >> 4;
    while (words.length <= w) words.push(0);
    words[w] |= 1 << (id & 15);
  }
  return String.fromCharCode(...words);
}

/** Apply effects exactly: flags and items added, takes removed, a vehicle replaces its type's old position. */
export function applyExact(state: QuestState, eff: QuestEffects, at: QuestPlace): QuestState {
  const flags = new Set(state.flags);
  eff.flags.forEach((f) => flags.add(f));
  const items = new Set(state.items);
  eff.items.forEach((i) => items.add(i));
  eff.takes.forEach((i) => items.delete(i));
  let vehicles = [...state.vehicles];
  for (const v of eff.vehicles) {
    vehicles = vehicles.filter((x) => x.type !== v.type);
    vehicles.push({ ...v });
  }
  return { flags, items, vehicles, gold: state.gold - eff.gold, place: eff.warp ?? at, fired: state.fired };
}

export function changes(state: QuestState, eff: QuestEffects, at: QuestPlace): boolean {
  if (eff.flags.some((f) => !state.flags.has(f)) || eff.items.some((i) => !state.items.has(i))) return true;
  if (eff.takes.some((i) => state.items.has(i))) return true;
  if (eff.vehicles.some((v) => !state.vehicles.some((x) => vehicleKey(x) === vehicleKey(v)))) return true;
  return !!eff.warp && (eff.warp.map !== at.map || eff.warp.x !== at.x || eff.warp.y !== at.y);
}
