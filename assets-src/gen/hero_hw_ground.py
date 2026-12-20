"""Pass HW (docs/HERO_WEAPON_PLAN.md D-HW36): the ground rule, the Python twin of src/scenes/battle/weapon/groundRule.ts.

A placed angled weapon whose lowest px would sit more than `tolerance` native px below the ground line (footRow + 1)
is turned about its grip point toward the nearer level in whole 11.25-degree steps (at most `maxTurn`, never past
level), then slid along its own axis by up to `slide` native px to rest its low end on the line. A weapon that does not
sink is never moved. Same maths and rounding as the runtime (Math.round = floor(v + 0.5)). The callers (hero_hw_poses
HoldAtlas) leave out drop grips, named frames and the planted hold. `rule` is weapon-motion.yaml `groundRule`.

  python3 -I assets-src/gen/hero_hw_ground.py --cases '[["warrior", "great_axe", "cast"], ...]'

prints, per case, the final placement HoldAtlas composes ({index, x, y, z} in cell native px, or null); the parity test
(tests/data/hwGroundParity.test.ts) compares it with the runtime's. D-HW38: a case may name a fourth element, the
animation the frame plays in. With `--off` each case is the OFF hand's weapon of a dual class (the frame's `off`
grip).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ANGLES = 32
STEP = 360 / ANGLES
LEVEL = 1e-6
EPS = 1e-9


def js_round(v: float) -> int:
    """Math.round: half up."""
    return math.floor(v + 0.5)


def sink_of(y: float, f: list, foot_row: int) -> int:
    """Native px the frame `f` with its top-left at row y (rounded as drawn) sinks below the ground line."""
    return js_round(y) + int(f[3]) - (foot_row + 1)


def rest(index: int, pos: tuple[float, float], frames: list, foot_row: int, rule: dict | None
         ) -> tuple[int, tuple[float, float]] | None:
    """(index, top-left) of the weapon rested on the ground, or None when it is left where it is (restOnGround)."""
    if not rule or index < 0 or index >= len(frames):
        return None
    x0, y0 = pos
    f0 = frames[index]
    if sink_of(y0, f0, foot_row) <= rule["tolerance"]:     # not below the line: untouched
        return None
    a = index * STEP
    if abs(math.sin(math.radians(a))) < LEVEL:              # already level: nothing to turn
        return None
    fx, fy = x0 + f0[4], y0 + f0[5]                          # the grip point stays on the fist
    # the low end's direction: the head's when it points down, else the foot's (opposite the head)
    d = a if math.sin(math.radians(a)) < 0 else (a + 180) % 360
    # toward the nearer level: down-left (270 < d < 360) +1 step up to 360, down-right -1 step to 180, straight
    # down (270) to the hero's front, screen-left
    sgn = 1 if d >= 270 else -1
    to_level = js_round(((360 - d) if sgn > 0 else (d - 180)) / STEP)
    steps = min(to_level, math.floor(rule["maxTurn"] / STEP + EPS))
    for k in range(steps + 1):                               # the fewest steps; k = 0: a slide alone may do
        i = (index + sgn * k) % ANGLES
        f = frames[i]
        _fx, _fy, _w, _h, gx, gy = f
        x, y = js_round(fx - gx), js_round(fy - gy)
        need = math.ceil(sink_of(y, f, foot_row) - rule["tolerance"] - EPS)
        # the slide runs along the axis toward its high end: floor(slide * |sin|) whole px of lift at most
        sd = math.sin(math.radians(d + sgn * k * STEP))
        cd = math.cos(math.radians(d + sgn * k * STEP))
        room = 0 if abs(sd) < LEVEL else math.floor(rule["slide"] * abs(sd) + EPS)
        if need <= room or k == steps:
            lift = max(0, min(need, room))
            dx = js_round(lift * cd / abs(sd)) if lift else 0
            return i, (float(x + dx), float(y - lift))
    return None


def off_place(wdef: dict, rec: dict, name: str, foot_row: int, rule: dict | None
              ) -> tuple[list, tuple[float, float], int | None]:
    """heldPlacement.ts `placeApart`, place `off`: (the weapon's atlas frame, its top-left in cell native px, its
    angle index or None for a named-frame weapon) of weapon entry `wdef` at the `off` grip of frame `name`'s recorded
    grip `rec`: the point and angle alone, then rested on the ground like the main hand's, but on a `drop` frame."""
    from gen.weapon_cut import atlas_frame
    g = rec["off"]
    f = atlas_frame(wdef, g, name)
    pos = (g["x"] - f[4], g["y"] - f[5])
    if "named" in wdef:
        return f, pos, None
    r = None if rec.get("drop") else rest(g["a"], pos, wdef["frames"], foot_row, rule)
    return (wdef["frames"][r[0]], r[1], r[0]) if r else (f, pos, g["a"])


def _off_case(at, cls: str, wid: str, name: str) -> dict | None:
    """`--off`: the off-hand weapon `wid` on frame `name` as HoldAtlas composes it, or None without an `off` grip."""
    from gen import hero_hw_hold as HD
    rec = at.entry(cls)["grips"].get(name) or {}
    if "off" not in rec:
        return None
    _f, pos, i = off_place(at.w["weapons"][wid], rec, name, HD.foot_row(at.a, at.entry(cls)), at.rule)
    return {"index": i, "x": pos[0], "y": pos[1], "z": at.off_z(cls, name, rec["off"])}


def main(argv: list[str]) -> int:
    if "--cases" not in argv:
        print(__doc__)
        return 2
    root = Path(__file__).resolve().parent.parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from gen.hero_hw_poses import HoldAtlas
    at = HoldAtlas()
    out = []
    for case in json.loads(argv[argv.index("--cases") + 1]):
        cls, wid, name = case[:3]
        anim = case[3] if len(case) > 3 else None      # D-HW38: the animation the frame plays in (optional)
        if "--off" in argv:                            # the off hand of a dual class (the second ground-parity block)
            at.anim = anim
            out.append(_off_case(at, cls, wid, name))
            continue
        p = at.placement(cls, name, wid, anim)
        out.append(None if p is None else {"index": p[0], "x": p[1][0], "y": p[1][1], "z": p[2]})
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
