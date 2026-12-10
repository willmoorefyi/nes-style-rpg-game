/**
 * CS-6 (docs/CLASSIC_SITES_PLAN.md 3.1 M11, the WATER wave's engine work): the derived flags of a site map, counted
 * by the party's steps on that map (in memory, per map, never saved; D-CS6, D-CS22). `MapDataSiteFields` extends
 * `MapDataTideFields` (types/sites.ts); the rules are `systems/fieldRulesTide.ts`.
 */

/** M11: a step-count tide. `highFlag` is held while `floor(steps / period)` is odd (low first). */
export interface MapTide {
  period: number;
  highFlag: string;
}

/** M11: a flame timer. A lever's `startFlag` (never a game flag: `FieldSites` and the solver route it here) starts or
 *  restarts it; `litFlag` is held while fewer than `steps` steps have passed on this map since then. */
export interface MapTimer {
  id: string;
  startFlag: string;
  litFlag: string;
  steps: number;
}

export interface MapDataTideFields {
  tide?: MapTide;
  timers?: MapTimer[];
}
