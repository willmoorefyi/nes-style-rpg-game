/**
 * `npm run sites [-- --only cs01,cs03]` (docs/CLASSIC_SITES_PLAN.md 4.3, pass CS): the per-site solver over every
 * site of `assets/data/sites.yaml`, one line each (OK, or FAIL with the failed checks); exit 1 on a failure.
 */
import { loadSiteRepo, solverInput } from '../src/sites/siteLoad.js';
import { solveSite } from '../src/sites/siteSolver.js';

const args = process.argv.slice(2);
const i = args.indexOf('--only');
const only = i >= 0 ? new Set(args[i + 1].split(',')) : null;
const repo = loadSiteRepo();
let bad = 0;
for (const site of repo.sites.sites) {
  if (only && !only.has(site.id)) continue;
  const input = solverInput(repo, site);
  if (typeof input === 'string') {
    console.log(`${site.id} ${site.name}: FAIL (${input})`);
    bad++;
    continue;
  }
  const t0 = Date.now();
  const r = solveSite(input);
  const tag = `${site.id} ${site.name}: ${r.ok ? 'OK' : 'FAIL'} (${site.maps.length} maps, ${site.doors.length} doors, ${r.states} states, ${Date.now() - t0} ms)`;
  console.log(r.ok ? tag : `${tag}\n  ${r.failures.join('\n  ')}`);
  if (!r.ok) bad++;
}
console.log(`sites: ${repo.sites.sites.length} sites, ${bad} failing`);
process.exitCode = bad ? 1 : 0;
