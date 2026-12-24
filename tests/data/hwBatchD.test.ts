/**
 * Pass HW P2, repair batch D (docs/HERO_WEAPON_PLAN.md D-HW33): the hand redraws of the painted-stub keys (HW2-07
 * white mage kneel, HW2-08 black wizard, HW2-09 white mage, HW2-10 monk) and of the red mage's heavy raise (HW2-14).
 * - `assets-src/gen/hero_hw_redraw.py`: its selftest (the ops and the marker rod on synthetic canvases), `check` (every
 *   recipe job in gen/hero_hw_redraw.yaml rebuilds its recorded render px for px, with the recorded layout and tool)
 *   and `verify` on the approved sheets: each stub's place (the round-2 anatomy labels, shifted with the key) holds no
 *   drawn px but outline, the black wizard's gold cast stub is not drawn again, every redrawn key's grip sits on its
 *   drawn fist, and the red mage's heavy raise holds the great sword overhead in two separate fists (92-125 deg) with a
 *   raise -> strike turn of at least 120 deg.
 *   Hardening: every monk stub (READY_GAUGE, DEFEND, VICTORY, EVADE, SLASH_WIND, SLASH_STRIKE, WALK_A, WALK_B) has its
 *   `clear` / `empty` rule and every redrawn key must carry a clearance rule; every op stays inside its key's guide
 *   slot (`hero_hw_redraw_bounds.py` selftest); `check` fails on an orphan hand-redraw render or an unrecorded job.
 * - `hero_hw.py check` for the four redrawn classes: the approved sheets re-import byte for byte from the recipes.
 * - `hero_hw_frames.py` (selftest, then check): the committed frame-regression manifest `gen/hero_hw_frames.json`.
 *   Only batch D's allow-listed frames (redrawn keys, the bridges / drops / aliases derived from them, and the WM / BW
 *   keys re-placed whole-px by their READY's redraw) differ from the pre-batch-D atlas; each matches its approved
 *   digest; every other frame, sheet entry, non-hw page and weapons file is the baseline's; the pinned caveats hold
 *   (BW `punch_b3` is `punch_recover`'s frame; monk `slash_strike`'s provisional 35.36 deg hold, G3's).
 *   The manifest is cumulative: a later batch appends its entry and is classified against the baseline overlaid by
 *   the earlier batches; batch D's own audit line (600 frames, 109 changed, 491 untouched against its pre-state)
 *   stays exact whatever batch follows it. A batch's `body`, `reverts` and `supersedes` must hold in its own transition
 *   (the cumulative selftest's stale, unknown and mismatched cases, synthetic and on disk, fail closed).
 * - The pre-D negatives: each of the monk's 14 stub rules (8 keys) rejects its committed pre-batch-D cell
 *   (`gen/fixtures/hw_pre_d/`), and malformed acceptance rules are listed, never raised.
 * A failed Python run fails with its exit code, stdout and stderr in the message.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

/** A Python run's stdout; a failed run throws with its command, exit code, stdout and stderr (a selftest's assertion
 * and a check's failure lines are on them), so the test report says what broke. */
const run = async (...args: string[]): Promise<string> => {
  try {
    return (await promisify(execFile)('python3', ['-I', ...args], { encoding: 'utf-8', maxBuffer: 1 << 24 })).stdout;
  } catch (e) {
    const x = e as { code?: number | string; stdout?: string; stderr?: string; message?: string };
    throw new Error(`python3 -I ${args.join(' ')} failed (exit ${String(x.code)})\n--- stdout ---\n${x.stdout ?? ''}`
      + `\n--- stderr ---\n${x.stderr ?? x.message ?? ''}`);
  }
};
const CLASSES = ['white_mage', 'black_wizard', 'monk', 'red_mage'];
const out: Record<string, string> = {};

describe('pass HW P2 batch D: hand redraws', () => {
  // the six Python runs are independent: started together, so the file's time is about the slowest one
  // (`hero_hw.py check black_wizard`, 18 s alone since the 2026-12-24 speed-up: the small-feature medians are skipped
  // for a locked palette and the rod erase runs on whole arrays; it was 71 s, and over 120 s inside the nightly verify
  // run, where three nightlies timed out at the old 120 s bound). The bound stays 300 s for the loaded nightly.
  beforeAll(async () => {
    const [redraw, frames, ...checks] = await Promise.all([
      run('assets-src/gen/hero_hw_redraw.py'),
      run('assets-src/gen/hero_hw_frames.py'),
      ...CLASSES.map((cls) => run('assets-src/gen/hero_hw.py', 'check', cls)),
    ]);
    out.redraw = redraw;
    out.frames = frames;
    CLASSES.forEach((cls, i) => { out[cls] = checks[i]; });
  }, 300_000);
  it('the redraw recipes rebuild their renders and the redrawn keys pass their acceptance', () => {
    expect(out.redraw).toContain('hero_hw_redraw_bounds selftest: OK');
    expect(out.redraw).toContain('hero_hw_redraw selftest: OK');
    expect(out.redraw).toMatch(/hero_hw_redraw check: OK \(\d+ jobs\)/);
    expect(out.redraw).toContain('hero_hw_redraw verify: OK');
    expect(out.redraw).toContain('hero_hw_redraw_accept selftest: OK');
  });
  it('every monk stub rule rejects its pre-batch-D cell (the committed fixture)', () => {
    expect(out.redraw).toContain('hero_hw_redraw_pre selftest: OK');
    expect(out.redraw).toContain('hero_hw_redraw pre-D negatives: OK (8 monk keys, 14 stub rules reject their pre-D cells)');
  });
  it('only the allow-listed frames differ from the pre-batch-D atlas, each as approved', () => {
    expect(out.frames).toContain('hero_hw_frames selftest: OK');
    expect(out.frames).toContain('hero_hw_frames cumulative selftest: OK');
    // batch F/L: the baseline plus batch D's whole entry is pinned by its canonical sha256 (a counts-only edit fails)
    expect(out.frames).toContain('hero_hw_frames_pin selftest: OK');
    expect(out.frames).toContain('hero_hw_frames check: OK (600 frames, ');
    // batch D's own figures, against its own pre-state: a later batch appends a line and never moves this one
    expect(out.frames).toContain(
      'batch D (hero_hw_redraw.yaml): 600 frames, 109 changed (derived 37, redrawn 28, replaced 44), 491 untouched');
  });
  it.each(CLASSES)('%s re-imports byte for byte', (cls) => {
    expect(out[cls]).toContain(`${cls}: OK`);
  });
});
