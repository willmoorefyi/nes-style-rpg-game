/**
 * Pass HW-S (the sword hold), WP3: the hold solver (design 2026-12-13, section 3; gate G14), run through the fast
 * tier as the other Python selftests are (hwBridgeRows, hwBatchD).
 * - `assets-src/gen/hero_hw_blade_hold.py selftest`: the solver on synthetic heroes (`hero_hw_solve_selftest.py`): the
 *   window and angle helpers, the layered shortest path, a passing frame kept with its point, angle and layer, a
 *   strike hanging down re-solved into the strike window, a lock row left alone, an infeasible kept pair releasing
 *   the frame further from its preferred angle, the 12 px fist-travel exemption, a point-only fault keeping its
 *   angle, the proposed `front` exception, and the intent table (`hero_hw_intent.yaml`) loading with every frame
 *   covered. WP5b (`hero_hw_solve_selftest_wp5b.py`): the rulings R11 (the fist mask keeps the piece on the fist
 *   centre), R13 (a kneel fist planted on the ground lays the sword flat), R14 (a pick that breaks only continuity
 *   is a lock row `by: solver`), R15 (`loose_hand`) and R16 (an infeasible frame gets no row).
 * - `hero_hw_blade_hold.py check` (G14): every committed hold table under `assets-src/gen/hero_hw_hold/` rebuilds
 *   byte for byte from the grip records, the intent table and its own lock rows; with no table yet it passes and
 *   says so ("0 tables").
 * A failed Python run fails with its exit code, stdout and stderr in the message.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync } from 'node:fs';

const TOOL = 'assets-src/gen/hero_hw_blade_hold.py';
const TABLES = 'assets-src/gen/hero_hw_hold';

/** The tool's stdout; a failed run throws with its command, exit code, stdout and stderr. */
const run = (...args: string[]): string => {
  try {
    return execFileSync('python3', ['-I', '-B', TOOL, ...args], { encoding: 'utf-8', maxBuffer: 1 << 24 });
  } catch (e) {
    const x = e as { status?: number | null; stdout?: string; stderr?: string; message?: string };
    throw new Error(`python3 -I -B ${TOOL} ${args.join(' ')} failed (exit ${String(x.status)})\n--- stdout ---\n`
      + `${x.stdout ?? ''}\n--- stderr ---\n${x.stderr ?? x.message ?? ''}`);
  }
};

describe('pass HW-S WP3: the sword hold solver', () => {
  it('the solver selftest passes (keep, strike, lock, unpin, travel, point, layer, table)', () => {
    expect(run('selftest')).toContain('hero_hw_blade_hold selftest: OK');
  });
  it('G14: every committed hold table rebuilds byte for byte (0 tables until the records are labelled)', () => {
    const tables = existsSync(TABLES)
      ? readdirSync(TABLES).filter((f) => f.endsWith('.json') && f !== 'report.json').length : 0;
    const out = run('check');
    if (tables === 0) expect(out).toContain('hero_hw_blade_hold check: OK (0 tables');
    else expect(out).toContain(`hero_hw_blade_hold check: OK (${tables} tables rebuilt byte for byte)`);
  }, 120_000);
});
