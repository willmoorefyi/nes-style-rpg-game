/**
 * Pass HW rule H9 (docs/HERO_WEAPON_PLAN.md D-HW38 / D-HW40: a weapon never disappears): the visibility check V1 of
 * hero_weapon_lint.py (assets-src/gen/hero_weapon_visible.py). Its selftest rebuilds the two real cases the check
 * missed in hw-weapons-v4 pass 1 (the white mage's katana on slash_wind, a 2-3 px hilt nub behind the hood; the
 * ninja's nunchaku on victory, a few grey px behind the raised fist) and the dragoon's knife on its fallback move's key 1
 * (behind the helm on the heavy group's row) and holds V1 to fail them; and over every class, weapon art shape and
 * frame of the committed data the check flags the known findings and nothing else.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';

describe('H9 visibility check V1 (hero_weapon_visible.py)', () => {
  it('fails the two cases it missed in hw-weapons-v4 pass 1', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/gen/hero_weapon_visible.py', '--selftest'], { encoding: 'utf8' });
    expect(out).toContain('2 missed cases, 0 failures');
  });

  // Factory task tf-85ju (2026-12-24): the check now holds a weapon as the game does for a class with attack moves
  // (the fallback group's rows for a family no move lists) and judges the frames of the move it plays. That found
  // the weapons of tests/fixtures/hw/h9Known.json hidden in the committed art (docs/agents/heroes.md "H9 on attack
  // moves": each is filed). The list only shrinks: a fix takes its rows out, and nothing may join it.
  it('flags exactly the known hidden weapons of the committed data (every class, weapon art shape and frame)', () => {
    const py = 'import sys, json; sys.path.insert(0, "assets-src"); from gen import hero_hw_poses as HP, hero_weapon_visible as V\n'
      + 'at = HP.HoldAtlas()\n'
      + 'print(json.dumps({f"{c}/{n}": sorted(f["msg"].split(" ")[0] for f in fl) '
      + 'for c in sorted(k[:-3] for k in at.a["sheets"] if k.endswith("@hw")) for n, fl in V.check_class(c, at).items()}))';
    const found = JSON.parse(execFileSync('python3', ['-I', '-c', py], { encoding: 'utf8' })) as Record<string, string[]>;
    const known = JSON.parse(readFileSync('tests/fixtures/hw/h9Known.json', 'utf8')) as Record<string, string[]>;
    // a fixture row is `<weapon> | <where> | <shown> of <its px>` as measured when it was pinned; only the weapon is held
    const weapons = Object.fromEntries(Object.entries(known).map(([k, rows]) => [k, rows.map((r) => r.split(' | ')[0]).sort()]));
    expect(found).toEqual(weapons);
  });
});
