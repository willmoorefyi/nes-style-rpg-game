/**
 * Pass HW-S (sword hold), WP8a: the native patch layer `assets-src/gen/hero_hw_patch.py` (design 2026-12-13, section
 * 5), run through the play tier as the other Python selftests are (hwGripRecord, hwBladeGates, hwBatchD).
 * - `selftest`: on a synthetic hero the clean patch passes and one seeded failure a G13 clause is caught (sha, alpha,
 *   region, inside, outside, applied, size, colour, box, foot, eyes; `hero_hw_patch_selftest.py` lists them), then
 *   the importer's hook (`apply`), the manifest scope (`scope`) and a recipe `check` cannot read.
 * - `check` (gate G13) on the committed recipe `assets-src/gen/hero_hw_patch.yaml`: every patch file has the recipe's
 *   sha256, stays inside its region (at most 24 x 24 px, at most 200 px changed), leaves the approved cell equal to
 *   the unpatched cut outside it, uses only colours the class's sheet already has, moves the figure's box and the
 *   foot row by at most 2 px (ruling R20, fix round 1b: an erased stub may move a side of the box up to 8 px inward)
 *   and does not lower the eye count.
 * - `hero_hw.py check <class>` for every patched class: the approved sheet is what the importer and its patches
 *   give, byte for byte (so a patch is never applied by hand).
 * - Every recipe row is pinned, by its sha256, in the `patches` scope of a `hero_hw_patch.yaml` batch of the frame
 *   manifest `assets-src/gen/hero_hw_frames.json` (the manifest's own check runs in hwBatchD.test.ts).
 * - Fix round 2: a row may say `derived: true` (a patch on a bridge or drop, painted by the atlas build after the warp:
 *   the black mage's eye on `kneel_in1`). The selftest covers its two hooks and where it may sit; `check` holds it to
 *   the same clauses against the frame as derived with no patch and the built atlas's cell; it is pinned like a key's.
 * A failed Python run fails with its exit code, stdout and stderr in the message.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { execFile } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { promisify } from 'node:util';
import { parse } from 'yaml';

const TOOL = 'assets-src/gen/hero_hw_patch.py';
const RECIPE = 'assets-src/gen/hero_hw_patch.yaml';

interface PatchRow { file: string; sha256: string; region: number[]; src: string; why: string; derived?: boolean }
interface Batch { id: string; recipe: string; patches?: Record<string, Record<string, string>> }

/** A Python run's stdout; a failed run throws with its command, exit code, stdout and stderr, so the test report
 * says what broke. */
const run = async (...args: string[]): Promise<string> => {
  try {
    return (await promisify(execFile)('python3', ['-I', '-B', ...args], { encoding: 'utf-8', maxBuffer: 1 << 24 })).stdout;
  } catch (e) {
    const x = e as { code?: number | string; stdout?: string; stderr?: string; message?: string };
    throw new Error(`python3 -I -B ${args.join(' ')} failed (exit ${String(x.code)})\n--- stdout ---\n${x.stdout ?? ''}`
      + `\n--- stderr ---\n${x.stderr ?? x.message ?? ''}`);
  }
};

const recipe = (existsSync(RECIPE) ? parse(readFileSync(RECIPE, 'utf8')) ?? {} : {}) as
  Record<string, Record<string, PatchRow>>;
const classes = Object.keys(recipe).sort();
const rows = classes.flatMap((cls) => Object.keys(recipe[cls]).map((key) => ({ cls, key, row: recipe[cls][key] })));
const out: Record<string, string> = {};

describe('pass HW-S WP8a: the native patch layer', () => {
  // the Python runs are independent: started together
  beforeAll(async () => {
    const [selftest, check, ...imports] = await Promise.all([
      run(TOOL, 'selftest'), run(TOOL, 'check'),
      ...classes.map((cls) => run('assets-src/gen/hero_hw.py', 'check', cls)),
    ]);
    out.selftest = selftest;
    out.check = check;
    classes.forEach((cls, i) => { out[cls] = imports[i]; });
  }, 120_000);

  it('the selftest passes (the clean patch; one seeded failure a G13 clause; apply, scope, an unreadable recipe)', () => {
    expect(out.selftest).toContain('hero_hw_patch selftest: OK');
  });

  it('check (G13) passes on every committed patch, and on none with a "no patches" line', () => {
    const note = rows.length ? `${rows.length} patch(es) of ${classes.length} class(es)` : 'no patches';
    expect(out.check).toContain(`hero_hw_patch check: OK (${note}; 0 failure(s))`);
  });

  it.each(classes)('%s re-imports byte for byte with its patches', (cls) => {
    expect(out[cls]).toContain(`${cls}: OK`);
  });

  it('every patch is pinned by its sha256 in a hero_hw_patch.yaml batch of the frame manifest', () => {
    const batches = (JSON.parse(readFileSync('assets-src/gen/hero_hw_frames.json', 'utf8')) as { batches: Batch[] })
      .batches.filter((b) => b.recipe === 'hero_hw_patch.yaml');
    for (const { cls, key, row } of rows) {
      const pins = batches.map((b) => b.patches?.[cls]?.[key]).filter((v) => v !== undefined);
      // the last batch that names the key holds the current file
      expect(pins[pins.length - 1], `${cls}/${key}`).toBe(row.sha256);
    }
    // and no batch names a patch the recipe has dropped without a later batch (a stale scope fails the manifest check)
    // D-HW42b: the last patched class (the black mage) is on rod copies, so the recipe has no row while the manifest keeps
    // its patch batches as history (`hero_hw_frames.py check` passes on them); only a row without a batch fails here
    if (rows.length > 0) expect(batches.length).toBeGreaterThan(0);
  });
});
