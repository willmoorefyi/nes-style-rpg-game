"""Pass HW (docs/HERO_WEAPON_PLAN.md D-HW37, the staff handling rules): the midpoint grip, the Python twin of
src/scenes/battle/weapon/midGrip.ts.

A weapon of a `midGrip.families` family (weapon-motion.yaml; the staff family) is held at its midpoint on every frame
that is not a planted hold or a drop grip: each weapon frame's grip point moves along the weapon's axis to `fraction`
of its length from the foot (the length and the recorded grip's distance from the head read off the level frame,
index 0), rounded as the runtime (Math.round = floor(v + 0.5)). A frame's `flip` turns the staff end for end about the
hand; a two-hand grip (`second`) is anchored at the fist nearer the head. Read by hero_hw_poses.HoldAtlas.
Rules S9-S11 (hw-weapons-v2): the per-frame fraction and the flip are retired; one fraction per class, and a frame's
staff angle (`classes.<cls>.angles.<frame>`, degrees) turns the pole about the same fist instead.
"""
from __future__ import annotations

import math

import yaml

from gen.hero_hw_hold import DATA
from gen.hero_hw_rows import class_row

ANGLES = 32
STEP = 360 / ANGLES


def js_round(v: float) -> int:
    """Math.round: half up."""
    return math.floor(v + 0.5)


def load() -> dict | None:
    """weapon-motion.yaml `midGrip`, or None."""
    return yaml.safe_load((DATA / "weapon-motion.yaml").read_text()).get("midGrip")


def mid_for(m: dict | None, cls: str, name: str, family: str | None, anim: str | None = None) -> dict | None:
    """{fraction, angle} of class `cls` on frame `name` with a weapon of `family`, or None (midGripFor). S9: the
    class's fraction on every frame; S11: the frame's staff angle (degrees) or None (the recorded grip's). D-HW38: an
    angle keyed `<frame>@<anim>` wins inside that animation."""
    if not m or not family or family not in m["families"]:
        return None
    c = class_row(m.get("classes"), cls) or {}                # D-HW48: own row, else copyOf's
    angles = c.get("angles") or {}
    angle = angles.get(f"{name}@{anim}") if anim is not None else None
    return {"fraction": c.get("fraction", m["fraction"]), "angle": angle if angle is not None else angles.get(name)}


def mid_frames(frames: list, fraction: float) -> list:
    """midFrames: every frame's grip point moved along the axis to `fraction` of the length from the foot."""
    f0 = frames[0]
    s = f0[4] - (1 - fraction) * f0[2]            # toward the head (native px along the axis)
    out = []
    for i, f in enumerate(frames):
        a = i * STEP * math.pi / 180                # the runtime's (i * ANGLE_STEP * Math.PI) / 180, same order
        # the head points along (-cos a, -sin a) in screen px
        out.append([f[0], f[1], f[2], f[3], js_round(f[4] - s * math.cos(a)), js_round(f[5] - s * math.sin(a))])
    return out


def mid_grip(g: dict, pose: dict) -> dict:
    """midGrip: the grip at the frame's staff angle (S11) when it has one, anchored at the second fist when it is nearer
    the head."""
    # angleIndex({angle}): Math.round(angle / STEP) mod 32 (the table holds grid angles, so the rounding is exact)
    a = g["a"] if pose.get("angle") is None else js_round(pose["angle"] / STEP) % ANGLES
    out = {**g, "a": a, "angle": a * STEP}
    if g.get("second"):
        r = a * STEP * math.pi / 180
        t = -(g["second"][0] - g["x"]) * math.cos(r) - (g["second"][1] - g["y"]) * math.sin(r)
        if t > 0:
            out["x"], out["y"] = g["second"][0], g["second"][1]
    return out


def load_carry() -> dict | None:
    """weapon-motion.yaml `carryGrip` (D-HW39, the hammer carry), or None."""
    return yaml.safe_load((DATA / "weapon-motion.yaml").read_text()).get("carryGrip")


def carry_for(c: dict | None, cls: str, name: str, family: str | None, anim: str | None) -> dict | None:
    """carryGripFor: {fraction, angle} of the carry grip (the hand near the head) of class `cls` on frame `name` inside
    animation `anim` with a weapon of `family`, or None. An angle keyed `<frame>@<anim>` wins over the frame's own."""
    if not c or not family or anim is None or family not in c["families"] or anim not in c["animations"]:
        return None
    angles = ((class_row(c.get("classes"), cls) or {}).get("angles")) or {}
    angle = angles.get(f"{name}@{anim}")
    return {"fraction": c["fraction"], "angle": angle if angle is not None else angles.get(name)}
