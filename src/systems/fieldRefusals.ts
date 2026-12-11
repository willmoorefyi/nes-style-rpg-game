/**
 * Playtest fix 4 (CS-L172, rule 38: "a blocking hazard says why when you walk into it"): the refusal line of a blocked
 * cell (`MapData.refusals`), pure. The rot mist of the Melmond Undercroft is the first user; any blocking site hazard
 * may carry one. Only the text: the cell blocks by its own terrain and patches, so the rules, the verifier and the
 * solver never read it.
 */
import type { MapData } from '../types/index.js';

/** The lines a step into the blocked cell `to` shows, or null (no refusal there, or its `unlessFlag` is held). */
export function refusalAt(map: Pick<MapData, 'refusals'>, to: { x: number; y: number },
  flags: ReadonlySet<string>): string[] | null {
  for (const r of map.refusals ?? []) {
    if (r.unlessFlag !== undefined && flags.has(r.unlessFlag)) continue;
    if (r.rects.some(([x0, y0, x1, y1]) => to.x >= x0 && to.x <= x1 && to.y >= y0 && to.y <= y1)) return r.text;
  }
  return null;
}
