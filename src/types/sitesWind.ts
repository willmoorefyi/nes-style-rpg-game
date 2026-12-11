/** CS-5 (M5 gusts, M9 cracks; fieldRulesWind.ts). */
export type GustDir = 'up' | 'down' | 'left' | 'right';

export interface MapGust {
  id: string;
  /** Rects [x0, y0, x1, y1], inclusive: where a step is caught by the wind. */
  rects: [number, number, number, number][];
  dir: GustDir;
  /** How many cells a step's drift carries the party (at most; 1 or 2, CS-L180). */
  cells: number;
  /** The gust blows only while this flag is set. */
  requiredFlag?: string;
  /** The gust is calmed (the louvres shut) while this flag is set. */
  calmFlag?: string;
}

export interface MapCrack {
  id: string;
  cells: [number, number][];
  /** Where a second step onto a marked cell drops the party. */
  drop: { map: string; entrance: string };
  /** Display flags, one per cell, set while the cell is marked (drawing only: the split art's patch). */
  flags?: string[];
  /** The line shown when a cell is first marked (else the default creak; a `once` crack: when it gives way). */
  text?: string[];
  /** CS-L181: the floor gives way at the first step (no mark first): a forced fall the route must take. */
  once?: boolean;
  /** CS-L181 (`once` only): a saved site flag set when it gives way, read only by the hole's patch (drawing). */
  brokenFlag?: string;
}
