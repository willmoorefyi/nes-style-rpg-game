/**
 * Pass RA, E14 (docs/REMIX_ATTACK_PLAN.md 6): the new-class recipe form of the HW importer
 * (`assets-src/gen/hero_hw_newclass.py`, with hero_hw_newfit.py and hero_hw_newgroups.py), run as the other HW Python
 * selftests are: a sheet's moves and key order, the hold groups a sheet carries, the partial flag, the grip's slide to
 * the fist on the rod's line and the layer read from the drawing. The reader of a rod partly hidden behind a painted
 * shield (hero_grip_hidden.py) runs inside hero_grip_rod's selftest (hwGripRod.test.ts).
 */
import { describe, expect, it } from 'vitest';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

describe('pass RA E14: the new-class recipe form', () => {
  it('hero_hw_newclass selftest passes', async () => {
    let out = '';
    try {
      out = (await promisify(execFile)('python3', ['-I', 'assets-src/gen/hero_hw_newclass.py', 'selftest'], { encoding: 'utf-8' })).stdout;
    } catch (e) {
      const x = e as { code?: number | string; stdout?: string; stderr?: string };
      throw new Error(`hero_hw_newclass.py failed (exit ${String(x.code)})\n${x.stdout ?? ''}\n${x.stderr ?? ''}`);
    }
    expect(out.trim()).toBe('hero_hw_newclass selftest: OK');
  }, 60_000);
});
