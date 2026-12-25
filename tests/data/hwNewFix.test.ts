/**
 * Pass RA, first feedback round (docs/agents/heroes.md, "One-figure fix renders"): the `fixes` rows of a new-class
 * recipe (`assets-src/gen/hero_hw_newfix.py`), run as the other HW Python selftests are. The selftest cuts the
 * legionnaire's committed sheets three times (as recorded; with a two-figure fix of sheet D made of its own cells;
 * with those figures exchanged and a one-figure fix of sheet A's KNEEL): a key that is not fixed and a frame not
 * derived from a fixed key never change, the fixed keys take the fix's body, grip and group rows, the palette and
 * the hand colours stay locked, the replaced renders' rows stay. It also runs `record` itself, twice, on a scratch fix
 * pack against a scratch copy of the recipe (`hero_hw_newfix_recordtest.py`): a recorder that raises (a helper moved
 * to another module, as once) fails here, and the repo's recipe and renders are not written. The recipe-side checks
 * alone run in hwNewClass.
 */
import { describe, expect, it } from 'vitest';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

describe('pass RA: one-figure fix renders of a new class', () => {
  it('hero_hw_newfix selftest passes', async () => {
    let out = '';
    try {
      out = (await promisify(execFile)('python3', ['-I', 'assets-src/gen/hero_hw_newfix.py', 'selftest'], { encoding: 'utf-8' })).stdout;
    } catch (e) {
      const x = e as { code?: number | string; stdout?: string; stderr?: string };
      throw new Error(`hero_hw_newfix.py failed (exit ${String(x.code)})\n${x.stdout ?? ''}\n${x.stderr ?? ''}`);
    }
    expect(out.trim()).toBe('hero_hw_newfix selftest: OK');
  }, 300_000);
});
