/**
 * The rename guard's command line (pass RN, docs/RENAME_PLAN.md section 6).
 *
 *   npx vite-node scripts/rename-guard.ts            the check the test runs: problems against the exemptions
 *   npx vite-node scripts/rename-guard.ts --list     every hit by path and line, with the exemption that covers it
 *
 * Until step 7 of the pass a `--record` mode rewrote a list of per-path counts; the list is now the short set of
 * exemptions in tests/data/renameAllow.ts, edited by hand (each entry has its reason).
 */
import { compareToExemptions, exemptionOf, scanTree } from '../tests/helpers/renameScan.js';
import { RENAME_EXEMPT } from '../tests/data/renameAllow.js';

const args = new Set(process.argv.slice(2));
const started = Date.now();
const found = scanTree('.');
const seconds = ((Date.now() - started) / 1000).toFixed(2);

if (args.has('--list')) {
  for (const [path, hits] of found) {
    for (const hit of hits) {
      const by = exemptionOf(path, hit, RENAME_EXEMPT);
      console.log(`${path}:${hit.line}: [${by ? by.id : 'NOT EXEMPT'}] ${hit.text.slice(0, 160)}`);
    }
  }
} else {
  const problems = compareToExemptions(found, RENAME_EXEMPT);
  for (const problem of problems) console.error(problem);
  console.log(`${found.size} paths with occurrences, ${problems.length} problem(s) (scan ${seconds} s)`);
  process.exit(problems.length > 0 ? 1 : 0);
}
