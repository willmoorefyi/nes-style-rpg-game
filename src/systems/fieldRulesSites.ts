/**
 * The site half of the field rules (docs/CLASSIC_SITES_PLAN.md 3.1, pass CS): levers and toggles on inspect cells
 * (M2), step plates and ordered stones (M3) and the dark with a carried light (M7, CS-2). Pure functions called by the scene (`FieldSites.ts`) and by the site
 * solver (`src/sites/siteSolver.ts`); the progression verifier never reaches them, because site maps are skipped
 * (plan 4.1). State comes in as plain sets and the in-memory sequence progress (D-CS6).
 */
import { resolveNPCDialog } from '../types/index.js';
import { flagsMet } from './fieldRulesNpc.js';
import type { MapDark, MapData, MapInspectCell, MapSequence } from '../types/index.js';

type Cell = { x: number; y: number };

/** What confirming at an inspect cell yields: its lines and the flags it sets or clears (M2). */
export interface InspectOutcome {
  lines: string[];
  setFlags: string[];
  clearFlags: string[];
  /** The lever's `shake` (ms), when it acted. */
  shake?: number;
}

export function inspectCellAt(map: Pick<MapData, 'inspect'>, cell: Cell): MapInspectCell | null {
  return map.inspect?.find((c) => c.x === cell.x && c.y === cell.y) ?? null;
}

/** Whether an inspect cell is a lever (it names a flag it sets, clears or toggles). */
export function isLever(c: MapInspectCell): boolean {
  return c.setFlag !== undefined || c.clearFlag !== undefined || c.toggleFlag !== undefined;
}

/**
 * M2: the outcome of confirming at an inspect cell. A plain cell gives its (conditional) text. A lever whose
 * `requiredFlag` is unmet shows `blockedText` (else `text`) and changes nothing. A `once` lever already pulled (its
 * `setFlag` set, its `clearFlag` clear) shows `text` and changes nothing. A toggle flips its flag and shows `onText`
 * or `offText`. Null when there is no inspect cell, or its text resolves to nothing.
 */
export function inspectOutcome(map: Pick<MapData, 'inspect'>, cell: Cell, flags: ReadonlySet<string>): InspectOutcome | null {
  const c = inspectCellAt(map, cell);
  if (!c) return null;
  const text = resolveNPCDialog(c.text, (f) => flags.has(f));
  const plain = (lines: string[]): InspectOutcome | null =>
    (lines.length > 0 ? { lines, setFlags: [], clearFlags: [] } : null);
  if (!isLever(c)) return plain(text);
  if (!flagsMet(c, flags)) return plain(c.blockedText ?? text);                // CS-7: requiredFlag and requiredFlags
  if (c.toggleFlag) {
    const on = !flags.has(c.toggleFlag);
    const lines = (on ? c.onText : c.offText) ?? text;
    return { lines, setFlags: on ? [c.toggleFlag] : [], clearFlags: on ? [] : [c.toggleFlag], ...(c.shake ? { shake: c.shake } : {}) };
  }
  const done = (c.setFlag === undefined || flags.has(c.setFlag)) && (c.clearFlag === undefined || !flags.has(c.clearFlag));
  if (c.once && done) return plain(text);
  return { lines: (c.onText ?? text), setFlags: c.setFlag ? [c.setFlag] : [], clearFlags: c.clearFlag ? [c.clearFlag] : [],
    ...(c.shake ? { shake: c.shake } : {}) };
}

/** Per sequence id, how many of its cells have been stepped on in order (in memory, reset on every map load). */
export type SequenceProgress = ReadonlyMap<string, number>;

export interface SequenceStep {
  progress: Map<string, number>;
  setFlags: string[];
  /** CS-2 fix2 (L26): the display flags of the sequences' progress, to set and to clear (drawing only). */
  showFlags: string[];
  hideFlags: string[];
  /** The `text` of each sequence this step completes. */
  lines: string[];
}

/**
 * M3: one step onto `cell`. For each sequence not yet solved (its flag unset): its next cell advances it, any other
 * of its cells resets it to 0 (or to 1 when that cell is its first), and the final cell sets its flag. A plate is a
 * sequence of one cell. Cells outside every sequence change nothing. CS-2: a correct step that does not complete it
 * shows `stepText`; a wrong cell that undoes progress already made shows `resetText` (then `stepText` when that cell
 * is the first, which starts it again).
 */
export function sequenceStep(map: Pick<MapData, 'sequences'>, progress: SequenceProgress, cell: Cell,
  flags: ReadonlySet<string>): SequenceStep {
  const out: SequenceStep = { progress: new Map(progress), setFlags: [], showFlags: [], hideFlags: [], lines: [] };
  for (const s of map.sequences ?? []) {
    if (flags.has(s.flag)) continue;
    const i = s.cells.findIndex(([x, y]) => x === cell.x && y === cell.y);
    if (i < 0) continue;
    const at = out.progress.get(s.id) ?? 0;
    const next = i === at ? at + 1 : (i === 0 ? 1 : 0);
    const shown = next >= s.cells.length ? s.cells.length : next;
    (s.stepFlags ?? []).forEach((f, k) => (k < shown ? out.showFlags : out.hideFlags).push(f));
    if (next >= s.cells.length) {
      out.progress.set(s.id, 0);
      out.setFlags.push(s.flag);
      out.lines.push(...(s.text ?? []));
    } else {
      out.progress.set(s.id, next);
      if (i !== at && at > 0) out.lines.push(...(s.resetText ?? []));
      if (next > 0 && (i === at || at > 0)) out.lines.push(...(s.stepText ?? []));
    }
  }
  return out;
}

/** The sequence cells of a map (a step there may change state). */
export function sequenceCells(map: Pick<MapData, 'sequences'>): MapSequence['cells'] {
  return (map.sequences ?? []).flatMap((s) => s.cells);
}

/** M7: whether a cell lies in the map's dark (inside one of its rects, or anywhere with `all`). */
export function inDark(dark: MapDark, x: number, y: number): boolean {
  return dark.all === true || (dark.rects ?? []).some(([x0, y0, x1, y1]) => x >= x0 && x <= x1 && y >= y0 && y <= y1);
}

/** M7: the light's radius in cells: `radius` while its flag is set (the lamp carried), else `radiusUnlit`. */
export function lightRadius(dark: MapDark, flags: ReadonlySet<string>): number {
  return flags.has(dark.lightFlag) ? dark.radius : dark.radiusUnlit;
}

/** M7: what the dark hides with the hero on `hero`: `hidden`, the dark cells beyond the light (drawn black), and
 *  `dim`, the dark cells in a one-cell rim just past it (drawn half dark). A cell is lit when its centre lies within
 *  radius + 0.5 of the hero's (a round light: radius 1 lights the 3x3 round the hero). Indices are y * width + x. */
export function darkView(map: Pick<MapData, 'dark' | 'width' | 'height'>, hero: Cell, flags: ReadonlySet<string>):
  { radius: number; hidden: Set<number>; dim: Set<number> } {
  const hidden = new Set<number>();
  const dim = new Set<number>();
  const dark = map.dark;
  if (!dark) return { radius: Infinity, hidden, dim };
  const r = lightRadius(dark, flags);
  const lit = (r + 0.5) ** 2;
  const rim = (r + 1.5) ** 2;
  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      if (!inDark(dark, x, y)) continue;
      const d = (x - hero.x) ** 2 + (y - hero.y) ** 2;
      if (d <= lit) continue;
      (d <= rim ? dim : hidden).add(y * map.width + x);
    }
  }
  return { radius: r, hidden, dim };
}
