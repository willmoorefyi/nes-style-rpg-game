/**
 * Pass HW-F (the weapon families): the hold groups of the hold tools (`--group`), run as the other Python tools are
 * (hwBladeSolve, hwBladeGates, whose `selftest` runs also cover the groups: the overlay of a group's intent table on
 * the sword's, the haft and pole rule modules with one seeded failure a new rule, planted rows).
 * - `hero_hw_blade_hold.py check --group G` (G14) and `hero_hw_gates.py check --group G` judge the tables under
 *   `assets-src/gen/hero_hw_hold/<G>/`; with no table of the group they pass and say so. `check` with no group walks
 *   the sword tables, then every group that has a table directory.
 * - A group whose intent table is a stub (parameters only) is refused by `solve`.
 * A failed Python run fails with its exit code, stdout and stderr in the message.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const HOLD = 'assets-src/gen/hero_hw_blade_hold.py';
const GATES = 'assets-src/gen/hero_hw_gates.py';
const TABLES = 'assets-src/gen/hero_hw_hold';
const GEN = 'assets-src/gen';

/** (exit code, stdout + stderr) of a tool run. */
const run = (tool: string, ...args: string[]): [number, string] => {
  try {
    return [0, execFileSync('python3', ['-I', '-B', tool, ...args], { encoding: 'utf-8', maxBuffer: 1 << 24, stdio: 'pipe' })];
  } catch (e) {
    const x = e as { status?: number | null; stdout?: string; stderr?: string; message?: string };
    return [x.status ?? -1, `${x.stdout ?? ''}${x.stderr ?? x.message ?? ''}`];
  }
};
const tablesOf = (dir: string): number => (existsSync(dir)
  ? readdirSync(dir).filter((f) => f.endsWith('.json') && f !== 'report.json').length : 0);
/** The hold groups: one intent overlay each, hero_hw_intent_<group>.yaml. */
const groups = readdirSync(GEN).map((f) => /^hero_hw_intent_(\w+)\.yaml$/.exec(f)?.[1]).filter((g): g is string => !!g);

describe('pass HW-F: the hold groups of the hold tools', () => {
  it('the seven groups of the design each have an intent overlay', () => {
    expect(groups.sort()).toEqual(['claw', 'great', 'haft', 'knife', 'nunchaku', 'rapier', 'staff']);
  });

  it.each(['haft', 'staff'])('G14 of hold group %s: its tables rebuild byte for byte (0 tables until the group is turned on)', (g) => {
    const n = tablesOf(`${TABLES}/${g}`);
    const [code, out] = run(HOLD, 'check', '--group', g, '--tables', `${TABLES}/${g}`);
    expect([code, out]).toEqual([0, expect.stringContaining(n === 0
      ? `hero_hw_blade_hold check: OK (0 tables of hold group ${g} in `
      : `hero_hw_blade_hold check: OK (${n} tables of hold group ${g} rebuilt byte for byte)`)]);
  }, 120_000);

  it('`check` with no group walks the sword tables, then every group with a table directory', () => {
    const [code, out] = run(HOLD, 'check');
    expect(code, out).toBe(0);
    const lines = out.trim().split('\n').filter((l) => l.startsWith('hero_hw_blade_hold check: OK'));
    // D-HW42b: with every class on rod copies no sword table is left; the tool then says so
    if (tablesOf(TABLES) === 0) expect(lines[0]).toContain('hero_hw_blade_hold check: OK (0 tables in ');
    else expect(lines[0]).toBe(`hero_hw_blade_hold check: OK (${tablesOf(TABLES)} tables rebuilt byte for byte)`);
    expect(lines.length).toBe(1 + groups.filter((g) => existsSync(`${TABLES}/${g}`)).length);
  }, 120_000);

  it('a stub group (parameters only) is not solved', () => {
    const dir = mkdtempSync(join(tmpdir(), 'hw-stub-'));
    try {
      const [code, out] = run(HOLD, 'solve', '--group', 'nunchaku', '--out', dir);
      expect([code, out]).toEqual([1, expect.stringContaining('its intent table is a stub')]);
      expect(readdirSync(dir)).toEqual([]);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  // D-HW42b: with no table at all the tool returns before it reads the group's intent table, so there is no refusal to see
  it.skipIf(tablesOf(TABLES) === 0)('an unknown group is refused with the list of groups', () => {
    const [code, out] = run(HOLD, 'check', '--group', 'spoon');
    expect(code).not.toBe(0);
    expect(out).toContain('no intent table for hold group spoon');
  });

  it('the gates of a hold group with no table pass and say so', () => {
    if (tablesOf(`${TABLES}/haft`) !== 0) return;      // once the group is on, hwBladeGates' kind of run judges it
    const [code, out] = run(GATES, 'check', '--group', 'haft', '--only', 'G2,G6,G8,G15');
    expect([code, out]).toEqual([0, expect.stringContaining('hero_hw_gates check: OK (0 tables in ')]);
    expect(out).toContain('hold group haft');
  }, 120_000);
});
