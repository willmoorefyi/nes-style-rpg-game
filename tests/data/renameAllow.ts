/**
 * The rename guard's exemptions (pass RN, docs/RENAME_PLAN.md section 6, "Its end state"): the few places where the
 * old name stays, each with its reason. Everything else in the checkout is clean, and tests/data/renameGuard.test.ts
 * fails on any occurrence these do not cover, and on an exemption that no longer covers anything (so the ones marked
 * `until` are removed by the step that makes them idle).
 *
 * This file is not scanned (it spells the patterns it exempts). Until step 7 of the pass it was a map from each
 * path to its count; the history of that list is in the plan's step results.
 */
import type { RenameExemption } from '../helpers/renameScan.js';

export const RENAME_EXEMPT: readonly RenameExemption[] = [
  {
    id: 'bibliography',
    path: 'docs/orig-facts/',
    reason: 'The bibliography (ruling 1A, replacement row 12): the research files behind the tables, kept as written, '
      + 'with the real title, the outside tools\' names and the URLs of their sources.',
  },
  {
    id: 'manifest-header',
    path: 'assets/data/orig-manifest.yaml',
    headerOnly: true,
    reason: 'The manifest\'s header names its sources (the second half of the bibliography, replacement row 12); '
      + 'the rows below it are data and are not exempt.',
  },
  {
    id: 'rename-plan',
    path: 'docs/RENAME_PLAN.md',
    reason: 'The plan of the pass: its inventory and the "old" column of its replacement table name what was renamed.',
  },
  {
    id: 'retired-scratch-path',
    inScanner: true,
    reason: 'The retired scratch folder under ~/temp (ruling 5A, replacement row 13): recorded provenance of a folder '
      + 'that no longer exists, mostly in approved art recipes. Rule 5 of tests/helpers/renameScan.ts does not match it.',
  },
  {
    id: 'launchd-labels',
    phrase: /dev\.ffgame\.[a-z-]+/g,
    until: 'step 8 (the tools repo renames and reinstalls the three launchd agents)',
    reason: 'The launchd agents\' labels (replacement row 15) are the labels installed on the machine today.',
  },
  {
    id: 'repo-folder',
    phrase: /personal\/ff-game/g,
    until: 'step 9 (the user moves the repo folder)',
    reason: 'The repo\'s folder on disk (replacement row 14) has this name until the user moves it.',
  },
];
