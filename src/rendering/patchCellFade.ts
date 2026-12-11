/**
 * CS-L151 (playtest fix 3): the fade of one cell of a lever-driven patch, pure (no PixiJS). `BakedMapRenderer`
 * crossfades a lever's patch over `PATCH_FADE_MS` (or draws a `flow` patch in cell by cell, patchFlow.ts) from the
 * frame its flag flips; a chest or NPC standing on such a patch whose `showIf` / `hideIf` is that flag (rule 32: the
 * Millrace's barge chest, shown once lock B is drained) fades in step with the patch at its own cell, from the same
 * moment, instead of popping in once the lever's dialog closes.
 */
import type { MapData } from '../types/index.js';
import { FLOW_EDGE_MS, flagCellDelay } from './patchFlow.js';

/** CS-3 (index Q9): a lever-driven patch crossfades over this many ms when its flag flips (the rules change at once). */
export const PATCH_FADE_MS = 500;

/** The flags a lever on the map sets, clears or toggles: the patches of these flags fade (the others switch at once). */
export function leverFlags(map: Pick<MapData, 'inspect'>): Set<string> {
  const out = new Set<string>();
  for (const c of map.inspect ?? []) for (const f of [c.setFlag, c.clearFlag, c.toggleFlag]) if (f) out.add(f);
  return out;
}

/** When a cell's change starts (ms after the flag flipped) and how long it takes. */
export interface CellFade { flag: string; delay: number; ms: number }

/**
 * The fade at (x, y) of the first lever-driven patch of one of `flags` that holds the cell, in the state `on` of
 * that flag (`hasFlag`): a flow patch being drawn in starts at the cell's flow delay and takes `FLOW_EDGE_MS`; every
 * other change (a crossfade in, any fade out) starts at once and takes `PATCH_FADE_MS`. Null: no such patch (the
 * change is instant, as before).
 */
export function patchFadeAt(map: Pick<MapData, 'inspect' | 'patches'>, delays: Map<string, Map<string, number>>,
  flags: readonly (string | undefined)[], x: number, y: number, hasFlag: (flag: string) => boolean): CellFade | null {
  const levers = leverFlags(map);
  for (const flag of flags) {
    if (!flag || !levers.has(flag)) continue;
    const holds = (map.patches ?? []).some((p) => p.flag === flag && p.cells.some(([cx, cy]) => cx === x && cy === y));
    if (!holds) continue;
    const delay = hasFlag(flag) ? flagCellDelay(map.patches ?? [], delays, flag, x, y) : undefined;
    return delay === undefined ? { flag, delay: 0, ms: PATCH_FADE_MS } : { flag, delay, ms: FLOW_EDGE_MS };
  }
  return null;
}

/** How far a cell's change has gone `elapsed` ms after its flag flipped: 0 (as before) to 1 (done). */
export function fadeProgress(f: Pick<CellFade, 'delay' | 'ms'>, elapsed: number): number {
  return Math.min(1, Math.max(0, (elapsed - f.delay) / f.ms));
}
