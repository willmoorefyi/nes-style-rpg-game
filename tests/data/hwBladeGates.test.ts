/**
 * Pass HW-S (the sword hold), WP4: the mechanical gates G1-G15 (design 2026-12-13, section 6, with the WP4
 * amendments), run as the other Python selftests are (hwBladeSolve, hwGripRecord).
 * - `assets-src/gen/hero_hw_gates.py selftest`: the solver's own table of a synthetic hero passes every gate (the
 *   solver's hard limits and the gates are one set of functions), and one seeded failure a gate is caught
 *   (`hero_hw_gates_selftest.py` lists them; `hero_hw_gates_selftest_wp5b.py`: rulings R11, R12, R14 and R16).
 * - `hero_hw_gates.py check`: every committed hold table under `assets-src/gen/hero_hw_hold/` passes G1-G15 (G11
 *   needs a pre-change snapshot and is skipped here); with no table yet it passes and says so ("0 tables").
 * - G10, the runtime's side: for every case the tool lists (`--json`: class x art shape x hold row, with no
 *   animation and inside each animation showing the frame) HeroWeaponView places the weapon where the twin does:
 *   frame index, x, y, layer, and the over cell on / off. Until a sheet is built with `bladeHold` there is no case
 *   (the mechanism itself is proven on a fixture by hwBladeHoldParity.test.ts).
 * A failed Python run fails with its exit code, stdout and stderr in the message.
 * HW-F: `check` with no --group judges the sword tables; a hold group's tables (the staff's, since F4) are judged the
 * same way by tests/data/hwHoldGroupGates.test.ts, a file a group so each stays inside the play tier's budget.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import type { HwSheetEntry } from '../../src/rendering/heroSheet.js';
import { expectRuntimeCases, type GateCase as Case } from '../helpers/hwGateCases.js';

const TOOL = 'assets-src/gen/hero_hw_gates.py';
const TABLES = 'assets-src/gen/hero_hw_hold';

/** The tool's stdout; a failed run throws with its command, exit code, stdout and stderr. */
const run = (...args: string[]): string => {
  try {
    return execFileSync('python3', ['-I', '-B', TOOL, ...args], { encoding: 'utf-8', maxBuffer: 1 << 26 });
  } catch (e) {
    const x = e as { status?: number | null; stdout?: string; stderr?: string; message?: string };
    throw new Error(`python3 -I -B ${TOOL} ${args.join(' ')} failed (exit ${String(x.status)})\n--- stdout ---\n`
      + `${x.stdout ?? ''}\n--- stderr ---\n${x.stderr ?? x.message ?? ''}`);
  }
};

const tables = existsSync(TABLES)
  ? readdirSync(TABLES).filter((f) => f.endsWith('.json') && f !== 'report.json').length : 0;
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
// D-HW42: a sheet imported from rod copies has hold groups and no table (its sword table is empty)
const held = Object.keys(atlas.sheets).filter((id) => (atlas.sheets[id] as HwSheetEntry).bladeHold?.families.length);

describe('pass HW-S WP4: the sword hold gates', () => {
  it('the gates selftest passes (the solver\'s own table is clean; one seeded failure a gate is caught)', () => {
    expect(run('selftest')).toContain('hero_hw_gates selftest: OK');
  });

  it('G1-G15 on every committed hold table, and G10 against the runtime (0 tables until the records are labelled)', () => {
    const dir = mkdtempSync(join(tmpdir(), 'hw-gates-'));
    let out: string;
    let cases: Case[];
    try {
      out = run('check', '--json', join(dir, 'gates.json'));
      cases = (JSON.parse(readFileSync(join(dir, 'gates.json'), 'utf8')) as { cases: Case[] }).cases;
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
    expect(out).toContain(`hero_hw_gates check: OK (${tables} tables in `);
    // a hold table and the built sheet go together: the atlas build copies the table into `bladeHold`
    expect(held.length).toBe(tables);
    if (tables === 0) {
      expect(cases).toEqual([]);
      return;
    }
    // G10: the runtime places every case where the twin does (tests/helpers/hwGateCases.ts)
    expect(cases.length).toBeGreaterThan(0);
    expectRuntimeCases(cases);
  }, 300_000);

  it('HW-F: every hold group with committed tables has its gates run (staff: hwHoldGroupGates, haft: hwBladeGatesHaft)', () => {
    const runners: Record<string, string> = { staff: 'tests/data/hwHoldGroupGates.test.ts', haft: 'tests/data/hwBladeGatesHaft.test.ts' };
    const groups = readdirSync(TABLES, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name).sort();
    expect(groups).toEqual(Object.keys(runners).sort());
    for (const f of Object.values(runners)) expect(existsSync(f), f).toBe(true);
  });
});
