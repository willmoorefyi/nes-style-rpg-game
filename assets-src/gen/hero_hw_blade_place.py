"""Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" section 3): where a hold row puts a weapon,
the Python twin of src/scenes/battle/weapon/bladeHold.ts `placeHold`.

A frame with a hold row is placed by the row alone: the idle hold (hero_hw_hold), the midpoint grip and the carry grip
(hero_hw_mid) are not consulted, only their mechanisms reused. A `plant` row stands the weapon upright at the row's
angle through the row's point, its foot on the ground line (hero_hw_hold.place; `minHead` px of weapon above the
fist, else at its own grip, as the idle hold does). Every other row places the weapon at the point: with the table's
`mid`, on the frames whose grip point is moved to that fraction of the weapon's length (hero_hw_mid.mid_frames), else
on the art's own grip point. A placement that is not planted is then rested on the ground (hero_hw_ground.rest), which
a solved row never needs (gate G7). With no `plant` and no `mid` (the sword table) this is the placement a blade hold
always had. Read by hero_hw_poses.HoldAtlas.placement and the hold solver's inputs.
"""
from __future__ import annotations

from gen import hero_hw_ground as HG
from gen import hero_hw_hold as HD
from gen import hero_hw_mid as HM


def planted(g: dict, hold: dict, frames: list, foot: int) -> tuple[int, tuple[float, float], bool] | None:
    """hero_hw_hold.place of a `plant` row: (frame index, top-left in cell px, planted); None on a level axis or for
    a row that is not `plant`. `g`: the row as a grip ({x, y, a, angle}); `frames`: the art's own frames."""
    if not hold.get("plant"):
        return None
    return HD.place({"angle": g["angle"], "dx": 0.0, "minHead": hold.get("minHead", 0)}, (g["x"], g["y"]), frames, foot)


def hold_frames(hold: dict, frames: list) -> list:
    """The frames a row that is not planted is placed on: the table's `mid` frames, else the art's own."""
    return HM.mid_frames(frames, hold["mid"]) if hold.get("mid") is not None else frames


def place_hold(g: dict, hold: dict, frames: list, foot: int, rule: dict | None
               ) -> tuple[int, tuple[float, float], bool]:
    """placeHold: (frame index, top-left in cell px, moved). `moved`: the weapon is not where the art's own grip
    point on the row's point puts it (planted, a `mid` table, or the ground rule moved it), so a composer must draw
    it at this top-left. `rule`: weapon-motion.yaml `groundRule` (None: no ground rule)."""
    r = planted(g, hold, frames, foot)
    if r and r[2]:
        return r[0], r[1], True                       # planted: the ground rule leaves it
    if not r:
        frames = hold_frames(hold, frames)
    i, pos = (r[0], r[1]) if r else (g["a"], (g["x"] - frames[g["a"]][4], g["y"] - frames[g["a"]][5]))
    rr = HG.rest(i, pos, frames, foot, rule)
    if rr:
        return rr[0], rr[1], True
    return i, pos, bool(r) or hold.get("mid") is not None
