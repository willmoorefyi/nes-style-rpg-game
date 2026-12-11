/**
 * CS-L146 (playtest fix 2, the Undercroft's clean water): a patch's `flow` reveal, pure (no PixiJS). When its flag is
 * set, a flow patch is drawn in cell by cell instead of crossfading whole: the cells of every patch of the same flag
 * and the same `flow.from` form one flow group; a cell's delay is its 4-step distance from `from` through the group's
 * cells, scaled so the farthest cell starts at `flow.ms`, and each cell fades in over `FLOW_EDGE_MS` from its delay (a
 * soft leading edge a few cells long). A gutter and the mist banks it feeds share a group, so the mist parts as the
 * water reaches it. A cell the group cannot reach starts at `ms`. Deterministic; nothing is saved: a map loaded with
 * the flag already set shows the patch whole. Clearing the flag crossfades the patch out as before.
 */
import type { CellXY, MapPatch } from '../types/quest.js';

/** The fade of one cell from its delay (ms). */
export const FLOW_EDGE_MS = 450;

const key = (x: number, y: number): string => `${x},${y}`;

/** Every flow patch's cells and their delays (ms): patch id -> cell key `x,y` -> delay. */
export function flowDelays(patches: readonly MapPatch[]): Map<string, Map<string, number>> {
  const groups = new Map<string, MapPatch[]>();
  for (const p of patches) {
    if (!p.flow) continue;
    const g = `${p.flag}|${key(...p.flow.from)}`;
    groups.set(g, [...(groups.get(g) ?? []), p]);
  }
  const out = new Map<string, Map<string, number>>();
  for (const members of groups.values()) {
    const flow = members[0].flow as { from: CellXY; ms: number };
    const cells = new Set(members.flatMap((p) => p.cells.map(([x, y]) => key(x, y))));
    const dist = new Map<string, number>([[key(...flow.from), 0]]);
    const queue: CellXY[] = [flow.from];
    for (let i = 0; i < queue.length; i++) {
      const [x, y] = queue[i];
      const d = dist.get(key(x, y)) as number;
      for (const [nx, ny] of [[x, y - 1], [x + 1, y], [x, y + 1], [x - 1, y]] as CellXY[]) {
        const k = key(nx, ny);
        if (cells.has(k) && !dist.has(k)) { dist.set(k, d + 1); queue.push([nx, ny]); }
      }
    }
    const far = Math.max(1, ...[...cells].map((k) => dist.get(k) ?? 0));
    for (const p of members) {
      const m = new Map<string, number>();
      for (const [x, y] of p.cells) {
        const d = dist.get(key(x, y));
        m.set(key(x, y), d === undefined ? flow.ms : (flow.ms * d) / far);
      }
      out.set(p.id, m);
    }
  }
  return out;
}

/** A flow cell's opacity `elapsed` ms after its flag was set (0 before its delay, 1 once its fade is done). */
export function flowAlpha(delay: number, elapsed: number): number {
  return Math.min(1, Math.max(0, (elapsed - delay) / FLOW_EDGE_MS));
}

/** The delay of cell (x, y) in any flow patch of `flag` (undefined: no flow patch of that flag holds it). */
export function flagCellDelay(patches: readonly MapPatch[], delays: Map<string, Map<string, number>>, flag: string,
  x: number, y: number): number | undefined {
  for (const p of patches) {
    if (p.flag !== flag) continue;
    const d = delays.get(p.id)?.get(key(x, y));
    if (d !== undefined) return d;
  }
  return undefined;
}

/** The time the last cell of `patches`' flow groups is fully drawn (ms after the flag; 0 without flow). */
export function flowDoneMs(delays: Map<string, Map<string, number>>): number {
  let max = -Infinity;
  for (const m of delays.values()) for (const d of m.values()) max = Math.max(max, d);
  return max === -Infinity ? 0 : max + FLOW_EDGE_MS;
}
