/**
 * Pass HW-S (sword hold), WP1: the grip record tool `assets-src/gen/hero_hw_grip.py`, run through the play tier as the
 * other Python selftests are (hwBatchD's hero_hw_redraw.py, hwBridgeRows' hero_bridge_rows.py).
 * - `selftest`: synthetic fists (drawn blobs with a known centre, box and forearm) through the snap, the box and its
 *   4 to 9 px clamp, the reject rules, the "open?" flag, the fist mask and the arrow grid; then the labellers' merge
 *   (disagreements, the adjudicator, `fore` left null), the sanity rules (lead left of rear, `fore` against the
 *   importer's forearm, an open box needing both labellers), the derived frames and `check`'s own failures, on a
 *   hand-written proposal; WP5b: the hand-name rulings R9 (today's grip in the fist the answers call the other hand:
 *   the hands are exchanged, `crossed`, with a note) and R10 (both hands on one box: a two-hand grip); pass HW-F F1
 *   (`hero_hw_grip_selftest_scope.py`): the sword set is unchanged, `propose --profiles` covers only the drawn keys
 *   and the bridges of the heavy, thrust, flail and punch profiles, the record's `ready` carries a profile's first
 *   bridge, and `apply --add` adds such frames to a record without rewriting any other frame.
 * - `check` (gate G1): every committed record `assets-src/gen/hero_hw_grip/<class>.json` matches the atlas (each
 *   frame's `body` digest), has lead left of rear unless `crossed`, and takes `weapon.hand` from weapon-motion.yaml
 *   `weaponHands`. With no record yet it passes and says `0 records`.
 * A failed Python run fails with its exit code, stdout and stderr in the message.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { execFile } from 'node:child_process';
import { readdirSync } from 'node:fs';
import { promisify } from 'node:util';

const TOOL = 'assets-src/gen/hero_hw_grip.py';
const RECORDS = 'assets-src/gen/hero_hw_grip';

/** A Python run's stdout; a failed run throws with its command, exit code, stdout and stderr, so the test report
 * says what broke. */
const run = async (...args: string[]): Promise<string> => {
  try {
    return (await promisify(execFile)('python3', ['-I', ...args], { encoding: 'utf-8', maxBuffer: 1 << 24 })).stdout;
  } catch (e) {
    const x = e as { code?: number | string; stdout?: string; stderr?: string; message?: string };
    throw new Error(`python3 -I ${args.join(' ')} failed (exit ${String(x.code)})\n--- stdout ---\n${x.stdout ?? ''}`
      + `\n--- stderr ---\n${x.stderr ?? x.message ?? ''}`);
  }
};
const out: Record<string, string> = {};

describe('pass HW-S WP1: the grip record', () => {
  // the two Python runs are independent: started together
  beforeAll(async () => {
    [out.selftest, out.check] = await Promise.all([run(TOOL, 'selftest'), run(TOOL, 'check')]);
  }, 120_000);
  it('the selftest passes (snap, box, rejects, merge, sanity, derived frames, check)', () => {
    expect(out.selftest).toContain('hero_hw_grip selftest: OK');
  });
  it('check (G1) passes on every committed record, and on none with a "0 records" line', () => {
    const records = readdirSync(RECORDS).filter((f) => f.endsWith('.json')).length;
    expect(out.check).toMatch(new RegExp(`hero_hw_grip check: OK \\(${records} records, \\d+ frames\\)`));
    if (records === 0) expect(out.check).toContain('hero_hw_grip check: OK (0 records, 0 frames)');
  });
});
