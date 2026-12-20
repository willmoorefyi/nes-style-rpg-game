"""Pass RA (RA3, docs/REMIX_ATTACK_PLAN.md 5.2 `float`): the grip of a rod no hand holds (the gravity line's weapon,
hovering before the open hands).

The engine draws a floating weapon at the frame's recorded grip point and angle alone
(`src/scenes/battle/weapon/heldPlacement.ts` `placedGrip`, `placeApart`): the weapon frame's own anchor (its hilt
point) goes on the point, the layer is always front, and there is no fist patch, hand rule, hold or ground rule. So
the recorded point is where the weapon's hilt point lies when the weapon lies on the drawn rod:

- the rod is the key's own by the layout box (the rod pieces with most of their px inside the key's box: the one
  figure of that box is the nearest), never by touching the figure, and it has no fist gap (a break is a fault);
- its direction is butt to tip (the cyan end; with no cyan, the angle the figure's rod was asked to point at);
- a rod drawn too long or too short keeps its middle: the stated rod (`NOMINAL` px, the float group's length, the
  long sword's level frame) is centred on the drawn one, and the grip is `HILT` px from the stated rod's butt (the
  long sword's anchor), so a sword lies over the drawn rod end to end and a longer weapon reaches past its tip.

`find` returns hero_grip_rod.find's dict; hero_hw's cut gives the grip `float: true` (no layer rule, no bare-copy
hand check, no hand fit, no fist patch: `is_float`). A dropped rod (DOWN) is still a `drop`, and a key with no rod
(`no_rod`, HURT) a `none`. A class whose every rod is floating (`base: float` / `mount`) has no hand colours
(`no_hands`): `lock` records none and a bare copy does not ask for them.

  python3 -I assets-src/gen/hero_grip_float.py selftest
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

if str(Path(__file__).resolve().parent.parent) not in sys.path:   # run as a script: make `gen` importable
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gen import hero_grip as G   # noqa: E402
from gen import hero_grip_rod as GR   # noqa: E402

KIND = "float"
NO_HAND_GROUPS = ("float", "mount")     # the hold groups of a rod no hand is on (weapon-motion.yaml holdGroups)
NOMINAL = 34.0          # native px: the float group's stated rod (the long sword's level frame)
HILT = 5.0              # native px from the butt: the long sword's anchor (the point the engine puts on the grip)
IN_BOX = 0.5            # a rod piece with more than this share of its px inside the key's box is the key's
GAP_MAX = 3.0           # native px: a longer break along a floating rod is a fault (no fist is on it)
LEN_MIN = 8.0           # native px: a shorter rod gives no direction


def is_float(g: dict | None) -> bool:
    """A recorded grip that no hand holds."""
    return bool(g and g.get("float"))


def no_hands(rec: dict) -> bool:
    """A class whose base rod no hand holds: it has no hand colours to lock or to ask for."""
    return rec.get("base") in NO_HAND_GROUPS


def floats(meta: dict, name: str) -> bool:
    """Frame `name` of an approved sheet (its battle.json `meta`) carries a floating grip: a drawn key's own, or a
    built frame (a bridge, an alias) of a sheet whose every held rod floats."""
    grips = meta.get("grips") or {}
    if name in grips:
        return is_float(grips[name])
    held = [g for g in grips.values() if "drop" not in g]
    return bool(held) and all(is_float(g) for g in held)


def float_classes(motion: dict) -> set[str]:
    """The classes of weapon-motion.yaml whose every attack move is `place: float` or `mount`: the engine draws their
    weapon at the recorded grip alone, in front, with no fist patch, hold or ground rule (heldPlacement.ts
    `placedGrip`, `placeApart`); the review pages do the same (hero_hw_poses.HoldAtlas)."""
    return {c for c, row in (motion.get("attackMoves") or {}).items()
            if row.get("moves") and all(m.get("place") in NO_HAND_GROUPS for m in row["moves"].values())}


def kind_of(fig: dict, kind: str) -> str:
    """The grip kind of a layout figure (hero_hw_newcopy.layout_grips): a figure drawn with a floating rod and no
    grip of its own is `float`; anything else keeps `kind`."""
    return KIND if fig.get("rod") in NO_HAND_GROUPS and fig.get("grip", "none") == "none" else kind


def find(rgb: np.ndarray, fg: np.ndarray, box, k: float, name: str = "key", tip: float | None = None) -> dict:
    """The floating rod of the key in `box` (render px; `k` render px per native px). `tip`: the angle (degrees,
    hero_grip.angle_of) the rod was asked to point at, for a rod that shows no cyan."""
    x0, y0, x1, y1 = (int(v) for v in box)
    inbox = np.zeros(fg.shape, bool)
    inbox[max(0, y0):y1, max(0, x0):x1] = True
    gr, cy = GR.masks(rgb)
    rod = np.zeros(fg.shape, bool)
    for p in G._pieces(gr | cy, GR.MIN_PIECE * k * k):
        if float((p & inbox).sum()) > IN_BOX * float(p.sum()):
            rod |= p
    out = {"kind": KIND, "marker": rod, "grips": [], "drop": None, "residual": 0.0, "log": [], "length": 0.0,
           "over_body": 0.0, "over_len": 0.0, "behind": 0.0, "float": True}
    if not rod.any():
        raise G.GripError(f"{name}: no rod in the box of a 'float' key")
    ys, xs = np.nonzero(rod)
    c, d, rms = G.fit(xs, ys)
    out["residual"] = round(rms / k, 3)
    if out["residual"] > GR.RESIDUAL_MAX:
        raise G.GripError(f"{name}: the floating rod's px do not lie on one line (residual {out['residual']} px, max "
                          f"{GR.RESIDUAL_MAX}; two rods in the box, or a bent rod)")
    t = (xs - c[0]) * d[0] + (ys - c[1]) * d[1]
    ts = np.sort(t)
    gap = float(np.diff(ts).max()) / k if len(ts) > 1 else 0.0
    if gap > GAP_MAX:
        raise G.GripError(f"{name}: a {gap:.1f} px break along a floating rod (it passes behind the figure, or a "
                          f"hand is on it: a 'float' rod is clear of the body)")
    out["length"] = round(float(ts[-1] - ts[0]) / k, 1)
    if out["length"] < LEN_MIN:
        raise G.GripError(f"{name}: a floating rod of {out['length']} px gives no direction (min {LEN_MIN})")
    is_tip = cy[ys, xs]
    if is_tip.any():
        if t[is_tip].mean() < t.mean():
            d = -d
    elif tip is not None:
        if GR._diff(G.angle_of(d), tip) > 90.0:
            d = -d
        out["log"].append(f"{name}: floating rod with no tip; the end nearer the asked {tip:.0f} deg is the tip")
    else:
        out["log"].append(f"{name}: floating rod with no tip; direction as fitted")
    t = (xs - c[0]) * d[0] + (ys - c[1]) * d[1]
    mid = (float(t.min()) + float(t.max())) / 2
    at = mid - (NOMINAL / 2 - HILT) * k          # the stated rod centred on the drawn one; HILT px from its butt
    out["grips"].append({"x": float(c[0] + d[0] * at), "y": float(c[1] + d[1] * at), "angle": G.angle_of(d),
                         "hand": "n"})
    ring = G._ring(rod)
    out["over_body"] = round(float((ring & fg & ~(gr | cy)).sum()) / max(1, int(ring.sum())), 3)
    out["log"].append(f"{name}: a floating rod (no hand on it), {out['length']} px against the stated {NOMINAL:.0f}; "
                      f"the grip is {HILT:.0f} px from the stated rod's butt, centred on the drawn rod")
    return out


def _sheet(rods: list[tuple[int, int, int, int, str]], size: int = 400) -> tuple[np.ndarray, np.ndarray]:
    """A magenta sheet with a grey figure at the middle of each 200 px box and the rods (x0, y0, x1, y1, tip end)."""
    rgb = np.full((size, size, 3), (255, 0, 255), np.uint8)
    for bx in (0, 200):
        for by in (0, 200):
            rgb[by + 60:by + 180, bx + 110:bx + 150] = (128, 128, 136)
    for x0, y0, x1, y1, end in rods:
        rgb[y0:y1, x0:x1] = (0, 255, 0)
        if end == "top":
            rgb[y0:y0 + 12, x0:x1] = (0, 255, 255)
        elif end == "left":
            rgb[y0:y1, x0:x0 + 12] = (0, 255, 255)
        elif end == "right":
            rgb[y0:y1, x1 - 12:x1] = (0, 255, 255)
    fg = (rgb != np.array([255, 0, 255], np.uint8)).any(-1)
    return rgb, fg


def selftest() -> list[str]:
    bad = []
    k = 4.0
    # an upright rod of the stated length, clear of the figure, in box 1; a level one of box 2 that reaches into box 1
    rgb, fg = _sheet([(40, 30, 52, 30 + 136, "top"), (150, 100, 150 + 136, 112, "left")])
    g = find(rgb, fg, (0, 0, 200, 200), k, "t/upright")
    q = g["grips"][0]
    if abs(q["angle"] - 90.0) > 1.0 or abs(q["x"] - 45.5) > 1.0 or abs(q["y"] - (30 + 136 - HILT * k)) > 2.0:
        bad.append(f"find: an upright rod of the stated length: tip up, the grip {HILT} px above its butt ({q})")
    if g["length"] != 33.8 or g["kind"] != KIND or not g["float"] or g["drop"] is not None or g["marker"][106, 200]:
        bad.append(f"find: the length, the kind and the box's own rod only ({g['length']}, {g['kind']})")
    g2 = find(rgb, fg, (200, 0, 400, 200), k, "t/level")
    q2 = g2["grips"][0]
    if abs(q2["angle"]) > 1.0 and abs(q2["angle"] - 360.0) > 1.0 or abs(q2["x"] - (150 + 136 - HILT * k)) > 2.0:
        bad.append(f"find: a level rod, tip left, is the box's that holds most of it ({q2})")
    if g2["over_body"] <= 0.0:
        bad.append("find: a rod across the neighbour's figure is still read (no touch rule), and says it is over a body")
    # a rod 35 % too long and one 21 % too short keep their middle: the grip is the same distance from the middle
    for ln in (184, 108):
        rgb, fg = _sheet([(40, 10, 52, 10 + ln, "top")])
        q = find(rgb, fg, (0, 0, 200, 200), k, "t/len")["grips"][0]
        want = 10 + ln / 2 - 0.5 + (NOMINAL / 2 - HILT) * k
        if abs(q["y"] - want) > 1.0:
            bad.append(f"find: a {ln} px rod: the stated rod is centred on it ({q['y']} for {want})")
    # no cyan: the asked angle names the tip's end; without one the fitted direction stands, logged
    rgb, fg = _sheet([(40, 30, 52, 166, "none")])
    up, down = (find(rgb, fg, (0, 0, 200, 200), k, "t/tip", tip=a)["grips"][0] for a in (80.0, 280.0))
    if abs(up["angle"] - 90.0) > 1.0 or abs(down["angle"] - 270.0) > 1.0 or up["y"] <= down["y"]:
        bad.append(f"find: a rod with no cyan takes the asked angle's end as its tip ({up}, {down})")
    if not any("direction as fitted" in s for s in find(rgb, fg, (0, 0, 200, 200), k, "t/tip")["log"]):
        bad.append("find: a rod with no cyan and no asked angle is logged")
    # refused: no rod in the box, a broken rod (a hand on it), two rods in one box, a stub
    for label, rods, box in (("no rod", [(240, 30, 252, 166, "top")], (0, 0, 200, 200)),
                             ("a break", [(40, 10, 52, 80, "top"), (40, 110, 52, 170, "none")], (0, 0, 200, 200)),
                             ("two rods", [(40, 30, 52, 166, "top"), (20, 100, 100, 112, "left")], (0, 0, 200, 200)),
                             ("a stub", [(40, 30, 52, 50, "top")], (0, 0, 200, 200))):
        rgb, fg = _sheet(rods)
        try:
            find(rgb, fg, box, k, "t/refused")
            bad.append(f"find: {label} is refused")
        except G.GripError:
            pass
    # the rod reader's own kinds are untouched: the same upright rod, clear of the figure, is no 'front' rod
    rgb, fg = _sheet([(40, 30, 52, 166, "top")])
    own = np.zeros(fg.shape, bool)
    own[60:180, 110:150] = True
    try:
        GR.find(rgb, fg, (0, 0, 200, 200), "front", k, "t/front", own=own)
        bad.append("hero_grip_rod.find: a rod clear of the figure is still no 'front' rod")
    except G.GripError:
        pass
    if kind_of({"rod": "float", "grip": "none"}, "front") != KIND or kind_of({"rod": "float", "grip": "drop"}, "drop") != "drop" \
            or kind_of({"rod": "sword", "grip": "none"}, "front") != "front" or kind_of({"rod": None}, "none") != "none":
        bad.append("kind_of: only a floating rod with no grip is `float`")
    if not no_hands({"base": "float"}) or no_hands({"base": "sword"}) or no_hands({}):
        bad.append("no_hands: a float-base class only")
    m = {"grips": {"ready": {"float": True}, "down": {"drop": {}}}}
    if not floats(m, "ready") or not floats(m, "idle_b") or floats(m, "down") or floats({"grips": {"ready": {"at": [1, 1]}}}, "idle_b") \
            or floats({"grips": {"ready": {"float": True}, "item": {"at": [1, 1]}}}, "idle_b") or floats({}, "ready"):
        bad.append("floats: a float key, or a built frame of an all-float sheet")
    mo = {"attackMoves": {"g": {"moves": {"a": {"place": "float"}}}, "h": {"moves": {"a": {"place": "float"}, "b": {"place": "held"}}}}}
    if float_classes(mo) != {"g"} or float_classes({}) != set():
        bad.append("float_classes: the classes whose every move floats")
    if not is_float({"float": True}) or is_float({"at": [1, 1]}) or is_float(None):
        bad.append("is_float")
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        errs = selftest()
        print("\n".join(errs) if errs else "hero_grip_float selftest OK")
        raise SystemExit(1 if errs else 0)
    raise SystemExit(__doc__)
