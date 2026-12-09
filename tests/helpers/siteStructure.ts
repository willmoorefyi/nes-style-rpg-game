/**
 * CS-3 (docs/CLASSIC_SITES_PLAN.md 9.4; CS-2's Q7, CS-L47): the structural test of a site's one-way links and its
 * forced lanes, generalised from site 8's drop test (`tests/sites/cs08_gloam.test.ts`) so sites 11 and 28 use it too.
 * S6 checks flags only; a drop, a hatch that opens one way or a gaze lane carries no flag, so these tests pin the
 * structure instead: what is lost when a link or a lane is taken away, and what a RED edit (a two-way hatch, a way
 * round a lane) would open.
 */
import { loadSiteRepo, solverInput } from '../../src/sites/siteLoad.js';
import { doorStarts, SiteGraph, type SiteSolverInput } from '../../src/sites/siteGraph.js';
import type { MapData, MapTransition } from '../../src/types/index.js';

/** The solver input of a built site. */
export function siteInput(id: string): SiteSolverInput {
  const repo = loadSiteRepo();
  const i = solverInput(repo, repo.sites.sites.find((s) => s.id === id)!);
  if (typeof i === 'string') throw new Error(i);
  return i;
}

/** The search from every door (fresh). */
export function reachedFromDoors(i: SiteSolverInput): SiteGraph {
  const g = new SiteGraph(i);
  g.explore(doorStarts(i).flatMap((d) => (d.state ? [d.state] : [])));
  return g;
}

/** The input with each map's transitions passed through `edit`. */
export function withTransitions(base: SiteSolverInput, edit: (map: MapData) => MapTransition[]): SiteSolverInput {
  return { ...base, maps: new Map([...base.maps].map(([id, m]) => [id, { ...m, transitions: edit(m) }])) };
}

/** The input with `cells` of map `id` blocked (a wall), or opened (floor) with `open`. */
export function withCells(base: SiteSolverInput, id: string, cells: readonly (readonly [number, number])[], open = false): SiteSolverInput {
  const m = base.maps.get(id)!;
  const collision = [...m.collision];
  for (const [x, y] of cells) collision[y * m.width + x] = open ? 8 : 1;
  return { ...base, maps: new Map([...base.maps, [id, { ...m, collision }]]) };
}

/** The targets (chest:, boss:, anchor:) of `want` the edited site still reaches: a needed link's loss leaves none. */
export function stillReached(i: SiteSolverInput, want: readonly string[]): string[] {
  const g = reachedFromDoors(i);
  return want.filter((t) => g.reached.has(t));
}
