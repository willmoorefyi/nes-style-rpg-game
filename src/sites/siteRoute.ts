/**
 * CS-1L, lesson L8 (docs/CLASSIC_SITES_PLAN.md 18): the solver's witness route through a site, for the fresh-save
 * browser walkthrough (`npm run sites:walk`, scripts/sites-walk.ts). From the first door that needs no site flag, the
 * shortest route (BFS) to the boss (CS-5: a quiet site with no boss, to the first state beside its first chest), then from the state after the boss the shortest route to a way out of the site.
 * A site with `shortcuts` (beacon-2x3: cs03's grotto raft) takes the shortest route to a state with every shortcut
 * flag set first, then on to the boss, so the walk pulls the shortcut's lever and checks its props too. A shortcut that
 * is the boss flag itself (cs13's ninjas' trail, opened by Mistfang's fall: playtest fix 2026-12-09) is set by the
 * boss fight, so it takes no detour.
 * Each step is the solver's own action: a step in a direction (onto a stair, a plate or the boss cell too), a lever
 * pulled in a direction, or a walk outside from a way out to another door (the browser plans that walk on the map
 * the door stands on).
 */
import { doorStarts, SiteGraph, type SiteAction, type SiteSolverInput, type SiteState } from './siteGraph.js';

export interface RouteStep {
  act: SiteAction;
  /** The state the action reaches (for an exit: the cell of the way out, on its map, with the flags held). */
  to: SiteState;
}

export interface SiteRoute {
  /** The door the walk starts at (index into `site.doors`). */
  door: number;
  start: SiteState;
  /** Start -> the boss (its last step starts the boss fight). */
  toBoss: RouteStep[];
  /** The state after the boss -> a way out (its last step is onto the way out's transition). */
  toExit: RouteStep[];
}

/** The witness route, or a reason when there is none (the solver's S1 / S2 then fail too). */
export function siteRoute(input: SiteSolverInput): SiteRoute | string {
  const starts = doorStarts(input);
  const door = starts.findIndex((d) => d.state && d.state.flags.length === 0);
  if (door < 0) return 'no door needs no site flag';
  const start = starts[door].state!;
  const shortcuts = (input.site.shortcuts ?? []).filter((f) => f !== input.site.boss);
  const toBoss: RouteStep[] = [];
  let origin = start;
  if (shortcuts.length) {
    const s = new SiteGraph(input);
    s.explore([start]);
    const cut = [...s.nodes.entries()].find(([, n]) => shortcuts.every((f) => n.flags.includes(f)) && !(input.site.boss && n.flags.includes(input.site.boss)));
    if (!cut) return `the shortcuts (${shortcuts.join(' ')}) are not reached before the boss from ${starts[door].door}`;
    toBoss.push(...s.routeTo(cut[0]).map(({ act, state }) => ({ act, to: state })));
    origin = cut[1];
  }
  const g = new SiteGraph(input);
  g.explore([origin]);
  const bossFlag = input.site.boss;
  const chest = bossFlag ? null : [...input.maps.values()].flatMap((m) => m.npcs.filter((n) => n.chestFlag).map((n) => ({ m: m.id, n })))[0];
  const boss = [...g.nodes.entries()].find(([, s]) => (bossFlag ? s.flags.includes(bossFlag)
    : !!chest && s.map === chest.m && Math.abs(s.x - chest.n.x) + Math.abs(s.y - chest.n.y) === 1));
  if (!boss) return bossFlag ? `the boss (${bossFlag}) is not reached from ${starts[door].door}` : `no chest reached from ${starts[door].door}`;
  toBoss.push(...g.routeTo(boss[0]).map(({ act, state }) => ({ act, to: state })));
  const after = new SiteGraph(input);
  after.explore([boss[1]]);
  const exit = [...after.exits.entries()][0];
  if (!exit) return `no way out after the boss at ${boss[1].map} (${boss[1].x},${boss[1].y})`;
  const [, { from, act }] = exit;
  const last = after.nodes.get(from)!;
  const toExit = after.routeTo(from).map(({ act: a, state }) => ({ act: a, to: state }));
  const dx = act.kind === 'step' ? act.dx : 0;
  const dy = act.kind === 'step' ? act.dy : 0;
  toExit.push({ act, to: { ...last, x: last.x + dx, y: last.y + dy } });
  return { door, start, toBoss, toExit };
}
