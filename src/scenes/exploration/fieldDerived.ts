/**
 * CS-6 (docs/CLASSIC_SITES_PLAN.md 3.3, D-CS17, M11): the derived flags of the map in play (a site map's tide and
 * flame timers), kept beside the game's flags so `fieldStateOf` (gates, transitions and the step rules) sees them as
 * the patches and the collision do. `FieldSites` sets the source for its game's flags on every map load; nothing
 * here is ever saved.
 */
const sources = new WeakMap<object, () => Iterable<string>>();

/** Sets (or, with null, clears) the derived flags read beside `flags` (a `GameFlags`). */
export function setDerivedSource(flags: object, fn: (() => Iterable<string>) | null): void {
  if (fn) sources.set(flags, fn); else sources.delete(flags);
}

/** The derived flags read beside `flags` now (none when no site map with a tide or timers is in play). */
export function derivedOf(flags: object): Iterable<string> {
  return sources.get(flags)?.() ?? [];
}
