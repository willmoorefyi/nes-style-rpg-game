/**
 * The site half of the field rules (docs/CLASSIC_SITES_PLAN.md 3.1, pass CS): levers and toggles on inspect cells
 * (M2) and step plates and ordered stones (M3). Pure functions called by the scene (`FieldSites.ts`) and by the site
 * solver (`src/sites/siteSolver.ts`); the progression verifier never reaches them, because site maps are skipped
 * (plan 4.1). State comes in as plain sets and the in-memory sequence progress (D-CS6).
 */
import { resolveNPCDialog } from '../types/index.js';
import type { MapData, MapInspectCell, MapSequence } from '../types/index.js';

type Cell = { x: number; y: number };

/** What confirming at an inspect cell yields: its lines and the flags it sets or clears (M2). */
export interface InspectOutcome {
  lines: string[];
  setFlags: string[];
  clearFlags: string[];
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
  if (c.requiredFlag && !flags.has(c.requiredFlag)) return plain(c.blockedText ?? text);
  if (c.toggleFlag) {
    const on = !flags.has(c.toggleFlag);
    const lines = (on ? c.onText : c.offText) ?? text;
    return { lines, setFlags: on ? [c.toggleFlag] : [], clearFlags: on ? [] : [c.toggleFlag] };
  }
  const done = (c.setFlag === undefined || flags.has(c.setFlag)) && (c.clearFlag === undefined || !flags.has(c.clearFlag));
  if (c.once && done) return plain(text);
  return { lines: (c.onText ?? text), setFlags: c.setFlag ? [c.setFlag] : [], clearFlags: c.clearFlag ? [c.clearFlag] : [] };
}

/** Per sequence id, how many of its cells have been stepped on in order (in memory, reset on every map load). */
export type SequenceProgress = ReadonlyMap<string, number>;

export interface SequenceStep {
  progress: Map<string, number>;
  setFlags: string[];
  /** The `text` of each sequence this step completes. */
  lines: string[];
}

/**
 * M3: one step onto `cell`. For each sequence not yet solved (its flag unset): its next cell advances it, any other
 * of its cells resets it to 0 (or to 1 when that cell is its first), and the final cell sets its flag. A plate is a
 * sequence of one cell. Cells outside every sequence change nothing.
 */
export function sequenceStep(map: Pick<MapData, 'sequences'>, progress: SequenceProgress, cell: Cell,
  flags: ReadonlySet<string>): SequenceStep {
  const out: SequenceStep = { progress: new Map(progress), setFlags: [], lines: [] };
  for (const s of map.sequences ?? []) {
    if (flags.has(s.flag)) continue;
    const i = s.cells.findIndex(([x, y]) => x === cell.x && y === cell.y);
    if (i < 0) continue;
    const at = out.progress.get(s.id) ?? 0;
    const next = i === at ? at + 1 : (i === 0 ? 1 : 0);
    if (next >= s.cells.length) {
      out.progress.set(s.id, 0);
      out.setFlags.push(s.flag);
      out.lines.push(...(s.text ?? []));
    } else {
      out.progress.set(s.id, next);
    }
  }
  return out;
}

/** The sequence cells of a map (a step there may change state). */
export function sequenceCells(map: Pick<MapData, 'sequences'>): MapSequence['cells'] {
  return (map.sequences ?? []).flatMap((s) => s.cells);
}
