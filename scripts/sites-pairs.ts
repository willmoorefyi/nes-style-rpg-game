/**
 * `npm run sites:pairs [-- --missing] [--only cs01,cs03]` (CS-1L, lesson L4; docs/CLASSIC_SITES_PLAN.md 18): every
 * flag-driven prop of every site (its maps, and its world elements' maps) with its off and on art, as the markdown
 * table a wave's art pack brief takes (L6). `--missing` lists only the pairs with art missing. The gate is
 * tests/data/siteStatePairs.test.ts; this lister always exits 0.
 */
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { validateSitesData } from '../src/core/schemaValidationSites.js';
import { missing, pairs, pairTable, type SourceMap, type StatePair } from '../src/sites/statePairs.js';

const args = process.argv.slice(2);
const i = args.indexOf('--only');
const only = i >= 0 ? new Set(args[i + 1].split(',')) : null;
const sites = validateSitesData(parse(readFileSync('assets/data/sites.yaml', 'utf-8')));
const source = (id: string): SourceMap => parse(readFileSync(`assets-src/maps/${id}.yaml`, 'utf-8')) as SourceMap;
const rows: Array<StatePair & { site: string }> = [];
for (const s of sites.sites) {
  if (only && !only.has(s.id)) continue;
  for (const m of s.maps) rows.push(...pairs(source(m.id)).map((p) => ({ ...p, site: s.id })));
  const flags = new Set((s.worldElements ?? []).map((e) => e.flag));
  for (const id of new Set((s.worldElements ?? []).map((e) => e.map))) {
    rows.push(...pairs(source(id)).filter((p) => flags.has(p.flag)).map((p) => ({ ...p, site: s.id })));
  }
}
const shown = args.includes('--missing') ? missing(rows) as Array<StatePair & { site: string }> : rows;
console.log(pairTable(shown));
console.log(`\nsites:pairs: ${rows.length} flag-driven props, ${missing(rows).length} with art missing`);
