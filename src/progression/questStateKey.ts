/**
 * The exact search's state keys (split from questSearch.ts, TS2-3): a state's flags and items as bitsets, its parked
 * vehicles and its place component, each part memoised per object for one search.
 */
import type { VehicleState } from '../types/index.js';
import type { QuestState } from './questTypes.js';
import { bitKey, vehicleKey } from './questStates.js';
import type { PlaceComponent } from './questPlaces.js';

/** A state's key: its flags and items as bitsets (NW-5: the 256x256 world's graphs passed 2,000,000 states, and the
 *  sorted name lists ran the search out of memory), the parked vehicles and the place component. */
export function stateKey(s: QuestState, comp: PlaceComponent, memo: KeyMemo): string {
  let v = memo.vehicles.get(s.vehicles);
  if (v === undefined) memo.vehicles.set(s.vehicles, v = s.vehicles.map(vehicleKey).sort().join(';'));
  let f = memo.sets.get(s.flags);
  if (f === undefined) memo.sets.set(s.flags, f = bitKey(s.flags, 'f'));
  let i = memo.sets.get(s.items);
  if (i === undefined) memo.sets.set(s.items, i = bitKey(s.items, 'i'));
  return `${f.length},${i.length}|${f}${i}|${v}|${compId(comp)}`;     // the lengths keep the two bitsets apart
}

/**
 * TS2-3: one search's key parts by object. A successor state shares its parent's flag set, item set or vehicle list
 * unless it changes them (settle and applyExact copy before they write, and nothing writes a state's sets or list
 * once it is in the search), so each is keyed once per object, not once per edge.
 */
export interface KeyMemo { sets: WeakMap<ReadonlySet<string>, string>; vehicles: WeakMap<readonly VehicleState[], string> }

/** Process-wide ids of the component keys (TS2-3: a short number in the state key; equal ids, equal component keys). */
const COMP_IDS = new Map<string, number>();
const COMP_ID_OF = new WeakMap<PlaceComponent, number>();
function compId(comp: PlaceComponent): number {
  let id = COMP_ID_OF.get(comp);
  if (id === undefined) {
    id = COMP_IDS.get(comp.key);
    if (id === undefined) COMP_IDS.set(comp.key, id = COMP_IDS.size);
    COMP_ID_OF.set(comp, id);
  }
  return id;
}

/** A fresh memo for one search. */
export function newKeyMemo(): KeyMemo {
  return { sets: new WeakMap(), vehicles: new WeakMap() };
}
