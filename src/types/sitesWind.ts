/** CS-5 (M5 gusts, M9 cracks; fieldRulesWind.ts). */
export type GustDir = 'up' | 'down' | 'left' | 'right';

export interface MapGust {
  id: string;
  /** Rects [x0, y0, x1, y1], inclusive: where a step is caught by the wind. */
  rects: [number, number, number, number][];
  dir: GustDir;
  /** How many cells a push carries the party (at most). */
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
  /** The line shown when a cell is first marked (else the default creak). */
  text?: string[];
}
