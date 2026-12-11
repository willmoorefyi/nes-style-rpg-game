/**
 * S7, playtest fix 4 (docs/CLASSIC_SITES_PLAN.md CS-L160; the user's rule 37: "a boss can never be walked past"). A
 * site boss is started by stepping on its trigger cell(s) (`scriptedEncounters` with the site's boss flag). The check
 * fails when:
 *
 * - **bypassed**: with the boss flag never set and the trigger cells shut, no cell, chest or way out the full search
 *   reaches is lost (everything "beyond" the boss is reached without the fight, or nothing lies beyond it);
 * - **not single file**: a trigger cell is entered from more than one cell the party reaches without the fight (a
 *   side of the trigger on the near side), or the cell before it (P, its one near-side neighbour) has a walkable side
 *   neighbour (the two cells across the approach direction): the hall is wider than one cell where the boss meets
 *   the party. A side of the trigger that opens onto what lies beyond it is allowed (the room begins there);
 * - **nothing beyond**: a trigger cell has no walkable neighbour that is lost without the fight (a side pocket).
 *
 * Walkable means a cell some state of the full search stands on. A site whose boss guards a chest (`MapNPC.guard`,
 * the fight is the chest) and a quiet site (no boss) are not checked.
 */
import { DIRS, doorStarts, SiteGraph, type SiteSolverInput } from './siteGraph.js';

const key = (map: string, x: number, y: number): string => `${map}:${x},${y}`;

/** The trigger cells of the site's boss (`map:x,y`). */
export function bossTriggers(input: SiteSolverInput): Array<{ map: string; x: number; y: number }> {
  const flag = input.site.boss;
  if (!flag) return [];
  return [...input.maps.values()].flatMap((m) => (m.scriptedEncounters ?? []).filter((e) => e.flag === flag).map((e) => ({ map: m.id, x: e.x, y: e.y })));
}

/** S7 for one site: the failures (empty when the boss can only be met on its single-file approach). */
export function bossApproach(input: SiteSolverInput, full: SiteGraph): string[] {
  const flag = input.site.boss;
  if (!flag) return [];
  const triggers = bossTriggers(input);
  if (!triggers.length) {
    const guarded = [...input.maps.values()].some((m) => m.npcs.some((n) => n.chestFlag && `${n.chestFlag}_GUARD` === flag));
    return guarded ? [] : [`${flag}: no trigger cell`];
  }
  const shut = new Set(triggers.map((t) => key(t.map, t.x, t.y)));
  const probe = new SiteGraph({ ...input, forbid: new Set([...(input.forbid ?? []), flag]), blocked: shut });
  probe.explore(doorStarts(input).flatMap((d) => (d.state && !d.state.flags.includes(flag) ? [d.state] : [])));
  const on = full.cells();
  const off = probe.cells();
  const lostCells = [...on].filter((c) => !off.has(c) && !shut.has(c));
  const lostTargets = [...full.reached].filter((t) => !t.startsWith('boss:') && !probe.reached.has(t));
  const out: string[] = [];
  const where = triggers.map((t) => `${t.map} (${t.x},${t.y})`).join(', ');
  if (!lostCells.length && !lostTargets.length) out.push(`${flag}: bypassed (every cell, chest and way out is reached without stepping on ${where})`);
  for (const t of triggers) {
    const at = `${flag} trigger ${t.map} (${t.x},${t.y})`;
    const nbs = DIRS.map(([dx, dy]) => ({ x: t.x + dx, y: t.y + dy, dx, dy })).filter((c) => on.has(key(t.map, c.x, c.y)) && !shut.has(key(t.map, c.x, c.y)));
    const near = nbs.filter((c) => off.has(key(t.map, c.x, c.y)));
    if (nbs.length === near.length) out.push(`${at}: nothing lies beyond it (every neighbour is reached without the fight)`);
    if (near.length !== 1) {
      out.push(`${at}: approached from ${near.length} cells (${near.map((c) => `${c.x},${c.y}`).join(' ')}), not single file`);
      continue;
    }
    const p = near[0];
    const [sx, sy] = [p.dy, p.dx];                     // across the approach direction
    // the approach cell's sides must be shut; a side of the trigger itself may open onto what lies beyond it (the
    // boss's room begins at the trigger), never onto the near side (already counted as a second approach)
    const sides = [[p.x + sx, p.y + sy], [p.x - sx, p.y - sy]].filter(([x, y]) => on.has(key(t.map, x, y)));
    if (sides.length) out.push(`${at}: a walkable side cell (${sides.map(([x, y]) => `${x},${y}`).join(' ')}) beside the trigger or its approach (${p.x},${p.y}), not single file`);
  }
  return out;
}
