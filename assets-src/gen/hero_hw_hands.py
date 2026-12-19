"""Pass HW (docs/HERO_WEAPON_PLAN.md D-HW38, the weapon hand rules): the Python twin of
src/scenes/battle/weapon/weaponHands.ts.

A frame's grip inside an animation: the recorded grip (the atlas's) unless weapon-motion.yaml
`weaponHands.classes.<cls>.<animation>.frames.<frame>` overrides it (`at`, `angle`, `z`, `inferred`: H7, a hand hidden
behind the body, always `back`). A frame named by one animation belongs to it wherever it plays; a shared frame
(READY: idle and walk) takes the caller's animation, else its recorded grip. Read by hero_hw_poses.HoldAtlas.
H8 (user ruling 2026-12-13, hw-weapons-v4): the layer follows the hand's screen side: the lead (screen-left) hand is
behind the body, the rear (screen-right) hand in front; a frame's own `z` is the explicit exception (with its `why`).
READY with no animation (or opening a cast or an attack) plays as the idle frame (hand_anim_of).
"""
from __future__ import annotations

import math

import yaml

from gen.hero_hw_hold import DATA
from gen.hero_hw_rows import class_row

ANGLES = 32
STEP = 360 / ANGLES


def load() -> dict | None:
    """weapon-motion.yaml `weaponHands`, or None."""
    return yaml.safe_load((DATA / "weapon-motion.yaml").read_text()).get("weaponHands")


def anim_of(h: dict | None, frame: str, anim: str | None = None) -> str | None:
    """animationOf: `anim` when it shows the frame, else the one animation naming it, else None."""
    if not h:
        return None
    if anim is not None and frame in (h["animations"].get(anim) or []):
        return anim
    owners = [a for a, fr in h["animations"].items() if frame in fr]
    return owners[0] if len(owners) == 1 else None


def layer_of_hand(hand: str) -> str:
    """layerOfHand (H8): lead -> back, rear -> front."""
    return "back" if hand == "lead" else "front"


def hand_anim_of(h: dict | None, frame: str, anim: str | None = None) -> str | None:
    """handAnimationOf: anim_of, else `idle` when the idle animation shows the frame."""
    a = anim_of(h, frame, anim)
    if a is None and h and frame in (h["animations"].get("idle") or []):
        return "idle"
    return a


def hand_grip(h: dict | None, cls: str, frame: str, anim: str | None, g: dict | None) -> tuple[dict | None, bool, str | None]:
    """handGrip: (grip, patch, animation). `patch`: the atlas fist patch belongs to this grip (no moved point, not
    inferred). Grips in the atlas form ({x, y, angle, a, z, ...})."""
    a = hand_anim_of(h, frame, anim)
    spec = (class_row((h or {}).get("classes"), cls) or {}).get(a) if a else None     # D-HW48: own row, else copyOf's
    o = (spec or {}).get("frames", {}).get(frame)
    z = (o or {}).get("z") or (layer_of_hand(spec["weaponHand"]) if spec else None)
    if not o:
        if g is None or z is None or g.get("z") == z:
            return g, True, a
        return {**g, "z": z}, True, a
    base = g
    if base is None and o.get("at") is not None and o.get("angle") is not None:
        base = {"x": o["at"][0], "y": o["at"][1], "angle": o["angle"], "z": "back"}
    if base is None:
        return None, False, a
    out = dict(base)
    if o.get("at") is not None:
        out["x"], out["y"] = o["at"][0], o["at"][1]
        out.pop("second", None)
        out.pop("twoHand", None)
    if o.get("angle") is not None:
        out["a"] = math.floor(o["angle"] / STEP + 0.5) % ANGLES      # angleIndex: Math.round, mod 32
        out["angle"] = o["angle"]
    elif "a" not in out:
        out["a"] = math.floor(out["angle"] / STEP + 0.5) % ANGLES
    if z:
        out["z"] = z
    if o.get("inferred"):
        out["inferred"] = True
        out["z"] = "back"
    return out, (o.get("at") is None and not o.get("inferred") and g is not None), a
