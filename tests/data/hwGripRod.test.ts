/**
 * Pass HW, D-HW41: the full-rod marker reader `assets-src/gen/hero_grip_rod.py` (a rod copy's green rod with a cyan tip),
 * run as the other HW Python selftests are. Synthetic rods at 32 angles (a sword with a butt past the fist, a rod ending
 * in the fist), no tip, cyan at both ends, a two-handed haft, stacked fists by a boot, a rod held over the torso (read,
 * and the erase fills the torso), a stray speck, a neighbour's rod, a drop; and the refusals (no rod, a rod on a
 * 'none' key, a rod off the figure, two crossing rods).
 */
import { describe, expect, it } from 'vitest';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

describe('pass HW D-HW41: the full-rod marker', () => {
  it('hero_grip_rod selftest passes', async () => {
    let out = '';
    try {
      out = (await promisify(execFile)('python3', ['-I', 'assets-src/gen/hero_grip_rod.py'], { encoding: 'utf-8' })).stdout;
    } catch (e) {
      const x = e as { code?: number | string; stdout?: string; stderr?: string };
      throw new Error(`hero_grip_rod.py failed (exit ${String(x.code)})\n${x.stdout ?? ''}\n${x.stderr ?? ''}`);
    }
    expect(out.trim()).toBe('hero_grip_rod selftest: OK');
  }, 60_000);
});
