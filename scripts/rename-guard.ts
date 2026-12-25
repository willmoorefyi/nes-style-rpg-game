/**
 * The rename guard's command line (pass RN, docs/RENAME_PLAN.md section 6).
 *
 *   npx vite-node scripts/rename-guard.ts            the check the test runs: problems against the allowlist
 *   npx vite-node scripts/rename-guard.ts --list     every hit, by path and line
 *   npx vite-node scripts/rename-guard.ts --record   rewrite tests/data/renameAllow.ts from the tree
 *
 * `--record` refuses to raise a count or to add a path (the list only shrinks); `--record --initial` wrote the first
 * list in step 1 and is for that step only.
 */
import { writeFileSync } from 'node:fs';
import { compareToAllowlist, scanTree } from '../tests/helpers/renameScan.js';
import { RENAME_ALLOW } from '../tests/data/renameAllow.js';

const ALLOW_PATH = 'tests/data/renameAllow.ts';
const args = new Set(process.argv.slice(2));

function render(counts: ReadonlyArray<readonly [string, number]>): string {
  const total = counts.reduce((sum, [, n]) => sum + n, 0);
  return [
    '/**',
    ' * The rename guard\'s allowlist (pass RN, docs/RENAME_PLAN.md section 6): every path that still carries the old',
    ' * name, to its number of occurrences (matching lines, plus one when the file\'s or folder\'s own name matches; a',
    ' * folder is keyed with a trailing slash). Written by `npx vite-node scripts/rename-guard.ts --record`, never by',
    ' * hand. It only shrinks: a step of the pass lowers it as it cleans, and tests/data/renameGuard.test.ts fails on a',
    ' * count above or below the tree\'s.',
    ' *',
    ` * Now: ${total} occurrences in ${counts.length} paths.`,
    ' */',
    'export const RENAME_ALLOW: Readonly<Record<string, number>> = {',
    ...counts.map(([path, n]) => `  '${path}': ${n},`),
    '};',
    '',
  ].join('\n');
}

const started = Date.now();
const found = scanTree('.');
const seconds = ((Date.now() - started) / 1000).toFixed(2);

if (args.has('--list')) {
  for (const [path, hits] of found) {
    for (const hit of hits) console.log(`${path}:${hit.line}: ${hit.text}`);
  }
} else if (args.has('--record')) {
  const counts = [...found].map(([path, hits]) => [path, hits.length] as const);
  const grown = counts.filter(([path, n]) => n > (RENAME_ALLOW[path] ?? 0));
  if (grown.length > 0 && !args.has('--initial')) {
    console.error('Not recorded: the list only shrinks, and these paths have more occurrences than their entries:');
    for (const [path, n] of grown) console.error(`  ${path}: ${n} (entry ${RENAME_ALLOW[path] ?? 'none'})`);
    process.exit(1);
  }
  writeFileSync(ALLOW_PATH, render(counts));
  const total = counts.reduce((sum, [, n]) => sum + n, 0);
  console.log(`${ALLOW_PATH}: ${total} occurrences in ${counts.length} paths (scan ${seconds} s)`);
} else {
  const problems = compareToAllowlist(found, RENAME_ALLOW);
  for (const problem of problems) console.error(problem);
  console.log(`${found.size} paths with occurrences, ${problems.length} problem(s) (scan ${seconds} s)`);
  process.exit(problems.length > 0 ? 1 : 0);
}
