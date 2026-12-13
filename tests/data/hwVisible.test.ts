/**
 * Pass HW rule H9 (docs/HERO_WEAPON_PLAN.md D-HW38 / D-HW40: a weapon never disappears): the visibility check V1 of
 * hero_weapon_lint.py (assets-src/gen/hero_weapon_visible.py). Its selftest rebuilds the two real cases the check
 * missed in hw-weapons-v4 pass 1 (the white mage's katana on slash_wind, a 2-3 px hilt nub behind the hood; the
 * ninja's nunchaku on victory, a few grey px behind the raised fist) and holds V1 to fail them; and the check passes on
 * every class, weapon art shape and animation frame of the committed data.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';

describe('H9 visibility check V1 (hero_weapon_visible.py)', () => {
  it('fails the two cases it missed in hw-weapons-v4 pass 1', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/gen/hero_weapon_visible.py', '--selftest'], { encoding: 'utf8' });
    expect(out).toContain('2 missed cases, 0 failures');
  });

  it('passes every class, weapon art shape and animation frame of the committed data', () => {
    const py = 'import sys; sys.path.insert(0, "assets-src"); from gen import hero_hw_poses as HP, hero_weapon_visible as V\n'
      + 'at = HP.HoldAtlas()\n'
      + 'print(sum(len(fl) for c in sorted(k[:-3] for k in at.a["sheets"] if k.endswith("@hw")) '
      + 'for fl in V.check_class(c, at).values()))';
    expect(execFileSync('python3', ['-I', '-c', py], { encoding: 'utf8' }).trim()).toBe('0');
  });
});
