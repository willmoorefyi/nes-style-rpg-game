/**
 * The per-site solver (docs/CLASSIC_SITES_PLAN.md 4.3, pass CS): a state search over one site's maps, outside the
 * progression verifier (no verifier entry imports it, so an edit costs no mutation-cache refill). A state is (map,
 * cell, the site's own flags, the sequence progress). Steps come from `fieldRules.fieldStep`, levers from
 * `fieldRulesSites.inspectOutcome` and plates from `sequenceStep`, the rules the game runs.
 *
 * A way out through a door re-enters the site at any of its other doors whose `reachNeeds` the state holds (CS-1 fix:
 * the beacon tower's lever raises the causeway to the cove's islet door).
 *
 * Checks: (S1) every chest, the boss and every anchor reachable from each door; (S2) from every reachable state a
 * way out of the site (a transition to a non-site map), without the EXIT spell; (S2') the same from each state
 * reloaded (its in-memory counters at their initial values); (S3) every transition names an existing map and
 * entrance; (S4) each site flag a site map reads is load-bearing (a chest, an anchor, the boss or the way out needs
 * it) or listed in `shortcuts`; (S5) every floor has a path to a floor with a door; (S6, CS-1L lesson L3) every
 * mechanic's flag is a real gate (`siteGates.ts`); (S7, playtest fix 4) the boss cannot be walked past and meets the party on a
 * single-file approach (`siteBoss.ts`; run when `bossCheck` is set, as the repository loader does). The state graph is `siteGraph.ts`.
 */
import { doorStarts, keyOf, SiteGraph, type SiteSolverInput } from './siteGraph.js';
import { linesNeeded, s6 } from './siteGates.js';
import { bossApproach } from './siteBoss.js';
import { s3, s5, siteReadFlags, targets } from './siteChecks.js';
export { siteReadFlags } from './siteChecks.js';
export type { SiteSolverInput } from './siteGraph.js';

export interface SiteSolverResult {
  ok: boolean;
  failures: string[];
  /** Reachable states (the fresh-load search). */
  states: number;
  /** Per check, its failures (empty when it holds). */
  checks: Record<'S1' | 'S2' | 'S2r' | 'S3' | 'S4' | 'S5' | 'S6' | 'S7', string[]>;
}

/** Runs S1-S6 and S2' for one site. */
export function solveSite(input: SiteSolverInput): SiteSolverResult {
  const checks: SiteSolverResult['checks'] = { S1: [], S2: [], S2r: [], S3: s3(input), S4: [], S5: s5(input), S6: [], S7: [] };
  const want = targets(input);
  const perDoor = doorStarts(input);
  for (const d of perDoor) {
    if (!d.state) { checks.S1.push(`door ${d.door}: its target entrance is missing`); continue; }
    const g = new SiteGraph(input);
    g.explore([d.state]);
    for (const t of want) if (!g.reached.has(t)) checks.S1.push(`door ${d.door}: ${t} unreachable`);
  }
  const graph = new SiteGraph(input);
  graph.explore(perDoor.flatMap((d) => (d.state ? [d.state] : [])));
  const fresh = new Map(graph.nodes);
  const reloads = [...fresh.values()].filter((s) => s.progress.length > 0).map((s) => ({ ...s, progress: [] }));
  graph.explore(reloads);
  const good = graph.good();
  for (const [k, s] of fresh) if (!good.has(k)) checks.S2.push(`no way out from ${s.map} (${s.x},${s.y}) [${s.flags.join(' ')}]`);
  for (const s of reloads) if (!good.has(keyOf(s))) checks.S2r.push(`no way out after a reload at ${s.map} (${s.x},${s.y})`);
  checks.S2 = checks.S2.slice(0, 10);
  if (!checks.S1.length) {
    const shortcuts = new Set(input.site.shortcuts ?? []);
    for (const f of siteReadFlags(input.maps)) {
      if (shortcuts.has(f)) continue;
      const probe = new SiteGraph({ ...input, forbid: new Set([f]) });
      probe.explore(perDoor.flatMap((d) => (d.state && !d.state.flags.includes(f) ? [d.state] : [])));   // a door that needs f is shut
      const lost = want.filter((t) => !probe.reached.has(t));
      const out = probe.good();
      const stuck = [...probe.nodes.keys()].some((k) => !out.has(k));
      if (!lost.length && !stuck) checks.S4.push(`${f} gates nothing (list it in shortcuts)`);
    }
    checks.S6 = [...s6(input, graph), ...linesNeeded(input, graph)];
    if (input.bossCheck) checks.S7 = bossApproach(input, graph);
  }
  const failures = Object.entries(checks).flatMap(([c, fs]) => fs.map((f) => `${c} ${f}`));
  return { ok: failures.length === 0, failures, states: fresh.size, checks };
}
