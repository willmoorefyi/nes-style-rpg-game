/**
 * The tier lists (tests/tiers.ts): every heavy and every listed verify file exists and is a test file, so a renamed
 * file cannot fall silently into the `play` project (whose guard, tests/timingReporter.ts, would then fail on it, or
 * which would then run a design proof on every merge); each group says why; no file is listed twice.
 */
import { existsSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { FAST_FILE_BUDGET_S, HEAVY_FILES, HEAVY_TESTS, VERIFY_DIRS, VERIFY_FILES, VERIFY_GROUPS } from './tiers.js';

describe('test tiers', () => {
  it.each(HEAVY_TESTS.map((t) => [t.file, t.why]))('%s exists and says why it is heavy', (file, why) => {
    expect(existsSync(file)).toBe(true);
    expect(file).toMatch(/^tests\/.+\.test\.ts$/);
    expect(why.length).toBeGreaterThan(20);
  });

  it('every listed verify file exists, outside the verify directories and the heavy files', () => {
    const missing = VERIFY_FILES.filter((f) => !existsSync(f) || !/^(tests|src)\/.+\.test\.ts$/.test(f));
    expect(missing).toEqual([]);
    const dirs = VERIFY_DIRS.map((d) => d.replace(/\*\*$/, ''));
    expect(VERIFY_FILES.filter((f) => dirs.some((d) => f.startsWith(d)) || HEAVY_FILES.includes(f))).toEqual([]);
    expect(new Set(VERIFY_FILES).size).toBe(VERIFY_FILES.length);
  });

  it('every verify group says why, and every verify directory exists', () => {
    for (const g of VERIFY_GROUPS) expect(g.why.length, g.files[0]).toBeGreaterThan(10);
    for (const d of VERIFY_DIRS) expect(existsSync(d.replace(/\/\*\*$/, '')), d).toBe(true);
  });

  it('the play-file budget is positive', () => {
    expect(FAST_FILE_BUDGET_S).toBeGreaterThan(0);
  });
});
