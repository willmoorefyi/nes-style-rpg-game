"""Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" section 3): what a hold group changes in the
solver's reading of a checkout. hero_hw_solve_inputs calls these; with the sword table every one of them returns what
the sword pass read (no `mid`, no `plant`, no extra context).

  shaped(shapes, mid)             the art shapes as the group grips them: with `grip.mid` each frame list has its grip
                                  point moved to that fraction of the weapon's length (hero_hw_mid.mid_frames, as the
                                  game's midFrames) and keeps the art's own frames as `own` (a planted pole is slid
                                  on those)
  today(at, cls, frame, anim, s)  today's drawn placement of shape `s` as a hold row would say it: {x, y, a, z} =
                                  the point the shape's (moved) grip lands on, the index, the layer; a weapon the idle
                                  hold plants today (D-HW34: a staff on idle and kneel; D-HW36: the knight's kneeling
                                  haft) is {x, y: the point its axis passes through, a, z, plant: True}
  group_ctx(intent)               the keys a group adds to the solver's context: model, plant, twoFist
  two_fist(intent, name, hr, cls) {two_fist: True} for a frame of the group's `twoFist.frames` whose other recorded
                                  fist is within `limits.twoFist.apart` px of the weapon fist (the haft runs through
                                  both), with `two_hand` when an `over_extra` rect lies on that fist (ruling R17: the
                                  second fist is drawn over the weapon and the row says `two_hand`). F3 (the haft
                                  group turned on): not where both hands share one box (ruling R10: one fist to the
                                  haft, no second point for it to run through) and not on a frame the group's
                                  `twoFist.oneHand` names for class `cls` (held in the weapon fist alone, by eye)
  fists_line(fr)                  the hold angle of the line from the weapon fist to the second fist, or None
  fists_axis(fr, ok)              F3: the hold angle the two fists give: `fists_line`, or its reverse when the second
                                  fist is BEHIND the grip, on the butt (the heavy keys: the record's weapon fist is the
                                  one nearer the head). `ok(angle)` says which of the two a rule's window allows (the
                                  line itself first); None when neither, or with no second fist
"""
from __future__ import annotations

import math


def shaped(shapes: list[dict], mid: float | None) -> list[dict]:
    if mid is None:
        return shapes
    from gen import hero_hw_mid as HM
    return [{**s, "frames": HM.mid_frames(s["frames"], mid), "own": s["frames"]} for s in shapes]


def today(at, cls: str, frame: str, anim: str | None, shape: dict) -> dict | None:
    """Today's placement of `shape` on `frame` inside `anim` through the checkout's twin `at` (HoldAtlas, its blade
    hold removed by the caller), or None when it draws no weapon there."""
    p = at.placement(cls, frame, shape["id"], anim)
    if p is None:
        return None
    from gen import hero_hw_hold as HD
    g, _patch, a = at.grip(cls, frame, anim, shape["id"])
    h = HD.hold_for(at.hold, at.families, cls, frame, shape["id"], a) if at.on else None
    own = shape.get("own", shape["frames"])
    r = HD.place(h, (g["x"], g["y"]), own, HD.foot_row(at.a, at.entry(cls))) if h else None
    if r and r[2]:                                      # planted today: the point is where the axis meets the fist
        fist = h.get("fist", (g["x"], g["y"]))
        return {"x": round(fist[0] + h["dx"], 2), "y": round(fist[1], 2), "a": int(p[0]), "z": p[2], "plant": True}
    # an upright weapon too short to plant is drawn on its own grip point (idleHold.ts): read it on the art's frames
    f = (own if r else shape["frames"])[p[0]]
    return {"x": round(p[1][0] + f[4], 2), "y": round(p[1][1] + f[5], 2), "a": int(p[0]), "z": p[2]}


def group_ctx(intent: dict) -> dict:
    if "group" not in intent:
        return {}
    return {"model": intent["model"], "plant": intent.get("plant") or {}, "twoFist": intent.get("twoFist") or {}}


def two_fist(intent: dict, name: str, hr: dict, cls: str | None = None) -> dict:
    spec = intent.get("twoFist") or {}
    a, b = hr["rec"].get("fist"), hr["other"].get("fist")
    if name not in spec.get("frames", []) or not a or not b or hr["hidden"] or hr["other"].get("vis") == "hidden":
        return {}
    if math.dist(a, b) > intent["limits"]["twoFist"]["apart"]:
        return {}
    if math.dist(a, b) < 1e-6 or name in (spec.get("oneHand") or {}).get(cls, []):      # F3: R10's one box; by eye
        return {}
    box = hr["other"].get("box")
    on = box and any(r["rect"][0] >= box[0] - 1 and r["rect"][1] >= box[1] - 1 and r["rect"][2] <= box[2] + 1
                     and r["rect"][3] <= box[3] + 1 for r in hr["extra"])
    return {"two_fist": True, **({"two_hand": True} if on else {})}


def fists_line(fr: dict) -> float | None:
    if not fr.get("two_fist"):
        return None
    a, b = fr["rec"]["fist"], fr["other"]["fist"]
    return math.degrees(math.atan2(-(b[1] - a[1]), -(b[0] - a[0]))) % 360.0 if math.dist(a, b) > 1e-6 else None


def fists_axis(fr: dict, ok=lambda angle: True) -> float | None:
    line = fists_line(fr)
    if line is None:
        return None
    return next((a for a in (line, (line + 180.0) % 360.0) if ok(a)), None)
