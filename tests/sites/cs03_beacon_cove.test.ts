/** Pass CS (docs/CLASSIC_SITES_PLAN.md 4.3): site cs03's solver checks S1-S5 and S2' hold; and (beacon-2x3) the
 *  grotto raft: the shortcut CS03_RAFT is the only way across the grotto's narrows, set only from the islet bank,
 *  so the tower ledge never reaches the cove before the beacon burns. */
import { describe, expect, it } from 'vitest';
import { loadSiteRepo, solverInput } from '../../src/sites/siteLoad.js';
import { solveSite } from '../../src/sites/siteSolver.js';
import { doorStarts, SiteGraph, type SiteSolverInput, type SiteState } from '../../src/sites/siteGraph.js';

const GROTTO = 'a1-lighthouse-grotto';
const CROSSING = new Set(['11,9', '12,9', '11,10', '12,10']);
const onIslet = (s: SiteState): boolean => s.map === GROTTO && s.y >= 11;
const onCrossing = (s: SiteState): boolean => s.map === GROTTO && CROSSING.has(`${s.x},${s.y}`);

function input(): SiteSolverInput {
  const repo = loadSiteRepo();
  const inp = solverInput(repo, repo.sites.sites.find((s) => s.id === 'cs03')!);
  if (typeof inp === 'string') throw new Error(inp);
  return inp;
}

function explore(inp: SiteSolverInput, doors: (d: string) => boolean): SiteState[] {
  const g = new SiteGraph(inp);
  g.explore(doorStarts(inp).flatMap((d) => (d.state && doors(d.door) ? [d.state] : [])));
  return [...g.nodes.values()];
}

describe('site cs03', () => {
  it('the solver finds every chest, the boss and the anchors from each door, and a way out from every state', () => {
    const r = solveSite(input());
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(100);
  });

  it('the raft is the narrows\' only crossing, and the islet bank and the raft need the beacon', () => {
    const all = explore(input(), () => true);
    expect(all.some(onCrossing)).toBe(true);
    expect(all.filter(onCrossing).every((s) => s.flags.includes('CS03_RAFT'))).toBe(true);
    expect(all.filter(onIslet).every((s) => s.flags.includes('CS03_BEACON'))).toBe(true);
    expect(all.filter((s) => s.flags.includes('CS03_RAFT')).every((s) => s.flags.includes('CS03_BEACON'))).toBe(true);
  });

  it('from the tower door with the beacon never lit, the ledge stays a dead end', () => {
    const inp = { ...input(), forbid: new Set(['CS03_BEACON']) };
    const states = explore(inp, (d) => d.endsWith(':a1_lighthouse'));
    expect(states.some((s) => s.map === GROTTO)).toBe(true);
    expect(states.some((s) => onIslet(s) || onCrossing(s) || s.map.startsWith('a1-cove'))).toBe(false);
    expect(states.some((s) => s.flags.includes('CS03_RAFT'))).toBe(false);
  });

  it('the windlass is wound only from the islet: the first way onto the islet bank is up from the cove', () => {
    // from the tower door alone: the ledge, the beacon, then out and over the causeway into the cove and up its stair
    const inp = input();
    const g = new SiteGraph(inp);
    g.explore(doorStarts(inp).flatMap((d) => (d.state && d.door.endsWith(':a1_lighthouse') ? [d.state] : [])));
    const key = (s: SiteState): string => [...g.nodes].find(([, v]) => v === s)![0];
    const islet = [...g.nodes.values()].filter((s) => onIslet(s) && !s.flags.includes('CS03_RAFT'));
    expect(islet.length).toBeGreaterThan(0);
    for (const s of islet.slice(0, 20)) {
      const route = g.routeTo(key(s));
      const firstIslet = route.findIndex((r) => onIslet(r.state));
      expect(firstIslet).toBeGreaterThan(0);
      expect(route[firstIslet - 1].state.map).toBe('a1-cove-b1');
    }
  });

  it('once across, the raft joins the tower ledge and the islet bank both ways', () => {
    const all = explore(input(), () => true);
    const rafted = all.filter((s) => s.map === GROTTO && s.flags.includes('CS03_RAFT'));
    expect(rafted.some((s) => s.y <= 8)).toBe(true);
    expect(rafted.some(onIslet)).toBe(true);
  });
});
