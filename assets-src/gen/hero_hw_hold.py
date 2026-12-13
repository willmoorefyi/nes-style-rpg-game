"""Pass HW (docs/HERO_WEAPON_PLAN.md D-HW34): the idle hold, the Python twin of src/scenes/battle/weapon/idleHold.ts.

A weapon of an `idleHold.families` family (weapon-motion.yaml; a weapon's family is its `family` in items.yaml) is
drawn upright in the `idleHold.frames` hero frames: at the hold angle (90 = up, or the class's `angle`), its axis
through the drawn fist (shifted `dx` native px for the class), slid along that axis until its lowest px sits on the
sheet's soles row (`footRow`). A weapon too short to reach the fist from the floor (less than `minHead` px of it
above the fist) is held upright at its own grip instead. Read by the review sheets (hero_hw_poses.py).
D-HW35: the kneel frames hold it too; a class's `frames.<frame>` override (dx, angle, fist [x, y], z) wins over the
class's own fields, which win over the default (the thief holds it in his front fist on the kneel).
"""
from __future__ import annotations

import math
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "assets" / "data"
ANGLES = 32


def load() -> tuple[dict, dict[str, str]]:
    """(the idleHold block, {weapon id: family})."""
    hold = yaml.safe_load((DATA / "weapon-motion.yaml").read_text())["idleHold"]
    items = yaml.safe_load((DATA / "items.yaml").read_text())
    return hold, {i["id"]: i.get("family") for i in items if i.get("type") == "weapon"}


def hold_for(hold: dict, families: dict[str, str], cls: str, name: str, wid: str | None) -> dict | None:
    """The class's hold ({angle, dx, minHead, fist?, z?}) when weapon `wid` is held upright on frame `name`, else None."""
    if not wid or name not in hold["frames"] or families.get(wid) not in hold["families"]:
        return None
    c = (hold.get("classes") or {}).get(cls) or {}
    f = (c.get("frames") or {}).get(name) or {}

    def pick(k, default):                       # the frame's override, then the class's, then the default
        return f.get(k, c.get(k, default))
    h = {"angle": float(pick("angle", hold["angle"])), "dx": float(pick("dx", 0)), "minHead": hold["minHead"]}
    if pick("fist", None) is not None:
        h["fist"] = tuple(float(v) for v in pick("fist", None))
    if pick("z", None):
        h["z"] = pick("z", None)
    return h


def foot_row(atlas: dict, entry: dict) -> int:
    """The sheet's soles row: the twin of battleAtlasPages.ts footRowOf (a paged sheet's own, else the atlas's)."""
    return int(entry["footRow"]) if entry.get("page") and "footRow" in entry else int(atlas["footRow"])


def place(h: dict, fist: tuple[float, float], frames: list, foot_row: int) -> tuple[int, tuple[float, float], bool] | None:
    """(frame index, the frame's top-left in cell px, planted). Same maths as idleHold.ts `placeHeld`; None on a level
    axis (the caller keeps the recorded placement, as placeHeld falls back to placeWeapon)."""
    index = math.floor(h["angle"] / (360 / ANGLES) + 0.5) % ANGLES     # Math.round (half up), as angleIndex
    _x, _y, w, hh, gx, gy = frames[index]
    a = math.radians(index * 360 / ANGLES)
    if abs(math.sin(a)) < 1e-6:                  # a level axis never meets the ground: the recorded placement
        return None
    fist = h.get("fist", fist)                   # D-HW35: a hold point override replaces the recorded fist
    fx, fy = fist[0] + h["dx"], fist[1]
    ground = foot_row + 1                       # the soles' row is the last drawn row: the ground is its bottom edge
    # The frame is cut tight, so its bottom edge is the weapon's lowest px. Slide the frame along its axis by s
    # (toward the foot, screen y down: +s * (cos a, sin a)) from "grip at the fist" until that edge meets the ground.
    s = (ground - hh - (fy - gy)) / math.sin(a)
    x, y = fx - gx + s * math.cos(a), ground - hh
    if fy - y < h["minHead"]:                    # too short to reach the fist from the floor: at its own grip
        return index, (math.floor(fx - gx + 0.5), fy - gy), False
    return index, (math.floor(x + 0.5), y), True    # Math.round, as the game
