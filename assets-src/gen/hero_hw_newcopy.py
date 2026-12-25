"""Pass RA, RA2 (docs/REMIX_ATTACK_PLAN.md 5.3, 6): what a new class's renders need beyond the legionnaire pair's (the
recipe form is hero_hw_newclass.py): the hunter pair's bow, long gun and thrown spear.

- Grip kinds (`layout_grips`): a pack's layout names a key's grip kind from its pose guide, so a move of the card's own
  pose says `none` although its figure holds a rod; the kind is the figure's: no `rod` (HURT, a `no_rod` key: the
  spear already thrown) -> `none` (no grip on that frame: the engine hides the overlay there), else the layout's kind,
  `front` where the layout says `none`.
- A dull marker (`marker_tol`, `snap`): a render whose rod colours drifted past hero_grip_rod.TOL is read with its own
  tolerance, recorded on its recipe row (`marker_tol`) and applied when the file is loaded (the px within it become
  the pure marker colours); never a hand edit of the file. Only when the sheet's bare copy has no px near it.
- Group copies (`judge`): a classic type copy holds the weapon as the sword copy does, so its angle and hand point are
  checked against the sword's. A new class's groups differ by design (a bow upright, a knife level): the angle is the
  copy's own; the tip is turned only when the copy shows no cyan tip. A group of ARM_GROUPS (the long gun: two hands
  on the rod) moves the arms, so its figure is not the base drawing's: it is imported with its grips only (the angle,
  the fist's place along the rod), on the base body, at the base body's fist. KNOWN MISMATCH: the body px of such a
  group are the base group's (the second hand is not on the gun); per-group body cells are not built.
- `mid` (MID_GROUPS): a pole and a long gun carry the fist's place along the rod; a bow is held at its middle (BOW_MID).
"""
from __future__ import annotations

import numpy as np

ARM_GROUPS = ("longgun",)
ROD_MIN = 6.0                  # native px: a copy's rod read shorter than this gives no angle
ARM_REAR = 0.35                # a long gun's fist under this share of the rod from its butt is the rear hand
MID_GROUPS = ("pole", "bow", "longgun")
BOW_MID = 0.5
TOLS = (115.0, 125.0, 140.0, 160.0, 175.0, 190.0)   # the per-render tolerances tried, smallest first (the h1 fix
#                                renders' rods are about 100,175,85: 155-175 off pure green; TOL_GUARD keeps it safe)
TOL_GAIN = 1.3                 # px within 125 over px within TOL: more than this is a dull marker
TOL_FULL = 0.92                # the tolerance taken holds this share of the px within the widest
TOL_GUARD = 15.0               # the bare copy has no px within the tolerance plus this


def _dist(rgb: np.ndarray) -> np.ndarray:
    from gen import hero_grip_rod as GR
    c = rgb.astype(np.float32)
    return np.minimum(np.sqrt(((c - GR.GREEN) ** 2).sum(-1)), np.sqrt(((c - GR.CYAN) ** 2).sum(-1)))


def marker_tol(rgb: np.ndarray, bare: np.ndarray) -> float | None:
    """The tolerance a render's rod colours need, or None (hero_grip_rod.TOL reads them, or no tolerance is safe): the
    smallest safe one that holds TOL_FULL of the px within the widest safe one."""
    from gen import hero_grip_rod as GR
    d = _dist(rgb)
    n = {t: int((d <= t).sum()) for t in (GR.TOL, *TOLS)}
    if n[125.0] <= TOL_GAIN * max(1, n[GR.TOL]):
        return None
    near = float(_dist(bare).min()) - TOL_GUARD        # only the tolerances the bare copy's own colours stay clear of
    safe = [t for t in TOLS if t < near]
    return next(t for t in safe if n[t] >= TOL_FULL * n[safe[-1]]) if safe else None


def snap(rgb: np.ndarray, tol: float) -> np.ndarray:
    """The render with every px within `tol` of a marker colour made that colour (the nearer of the two)."""
    from gen import hero_grip_rod as GR
    c = rgb.astype(np.float32)
    dg, dc = np.sqrt(((c - GR.GREEN) ** 2).sum(-1)), np.sqrt(((c - GR.CYAN) ** 2).sum(-1))
    out = rgb.copy()
    out[(dg <= tol) & (dg < dc)] = GR.GREEN.astype(np.uint8)
    out[(dc <= tol) & (dc <= dg)] = GR.CYAN.astype(np.uint8)
    return out


def layout_grips(lay: dict) -> dict:
    from gen import hero_grip_float as GF
    figs = (lay.get("newclass") or {}).get("figures") or {}
    out = {}
    for x in lay["keys"]:
        kind = lay["grips"][x]
        if x in figs:
            kind = "none" if figs[x].get("rod") is None else ("front" if kind == "none" else kind)
            kind = GF.kind_of(figs[x], kind)     # a rod no hand holds (hero_grip_float.py)
        out[x] = kind
    return out


ROW_MADE = ("job", "sheet", "file", "sha256", "tool", "marker", "copies", "bare", "layout", "key_copies", "rod_angles",
            "second_rod", "key_groups", "rods", "marker_tol", "keys")   # what `record` writes on a sheet's (a fix's) row
ROW_KEPT = ("key_files", "recolour", "k_lock", "fixes")           # hand-written rows: they stay whatever the render
PART_MADE = {"bare": ("file", "sha256", "keys"), "layout": ("keys", "boxes", "grips", "scale", "canvas", "model_heights"),
             "second_rod": ("shaft", "tip", "keys"), "rod": ("file", "sha256", "marker_tol")}


def carry_hand_set(old: dict, row: dict, tag: str) -> list[str]:
    """`record` on a sheet that was recorded before: what was set by hand on the old row is carried into the new row
    while the render it was set for is the same file (its sha256). Hand-set is (1) every field `record` does not
    write: on the row (`oversize`, ...), on its bare copy (`key_scale`, `palette_skip`, `wide`), its layout
    (`key_scale`, `ignore`), its second rod (`near`) and a group copy; (2) a `marker_tol` and a key's `rod_angles`
    value that differ from what `record` reads now (the same file gives the same reading, so the difference was set
    by hand: kept and named). A field of a render that changed is dropped and named in the report (it was set for
    the other drawing); ROW_KEPT stay either way. Returns the report lines."""
    out = []

    def carry(o: dict, n: dict, same: bool, what: str, made, wins=()) -> None:
        for k, v in o.items():
            if k in made and k not in wins:
                continue
            if same and k in n and n[k] != v:
                out.append(f"{tag}{what}: hand-set `{k}: {v}` kept (record reads {n[k]})")
            if same:
                n[k] = v
            elif k not in n:
                out.append(f"{tag}{what}: hand-set `{k}: {v}` dropped (the render changed: set it again if it still applies)")

    if not old:
        return out
    row.update({k: old[k] for k in ROW_KEPT if k in old})
    same = old.get("sha256") == row.get("sha256")
    carry({k: v for k, v in old.items() if k not in ROW_KEPT}, row, same, "", ROW_MADE, ("marker_tol",))
    ob, nb = old.get("bare"), row.get("bare")
    if isinstance(ob, dict) and isinstance(nb, dict):
        carry(ob, nb, ob.get("sha256") == nb.get("sha256"), " bare copy", PART_MADE["bare"])
    carry(old.get("layout") or {}, row.get("layout") or {}, same, " layout", PART_MADE["layout"])
    if old.get("second_rod") and row.get("second_rod"):
        carry(old["second_rod"], row["second_rod"], same, " second rod", PART_MADE["second_rod"])
    if old.get("rod_angles"):
        ang = dict(row.get("rod_angles") or {})
        carry(old["rod_angles"], ang, same, " rod_angles", (), tuple(old["rod_angles"]))
        if ang:
            row["rod_angles"] = ang
    for g, n in (row.get("rods") or {}).items():
        o = (old.get("rods") or {}).get(g) or {}
        carry(o, n, o.get("sha256") == n.get("sha256"), f" {g} copy", PART_MADE["rod"], ("marker_tol",))
    return out


def row_extras(lay: dict) -> dict:
    """The recipe row's fields read from the pack's figures: `key_copies` {KEY: [groups]} (the group copies each key
    is drawn in: a move's row is copied for its own groups only) and `rod_angles` {KEY: deg} (where the figure's rod
    was asked to point: the tip's end of a rod that shows no cyan)."""
    figs = (lay.get("newclass") or {}).get("figures") or {}
    out = {"key_copies": {x: list(figs[x].get("copies") or []) for x in lay["keys"] if x in figs}}
    ang = {x: float(figs[x]["angle"]) for x in lay["keys"] if x in figs and figs[x].get("angle") is not None}
    from gen import hero_hw_dual as DU
    return {**out, **({"rod_angles": ang} if ang else {}), **DU.row_field(lay)}      # RA3: a dual class's second rod


def guide_heights(lay: dict, approved=None) -> dict:
    """`layout.model_heights` of a sheet: the heights its figures are meant to stand at (native px). A key guided by
    the model's cell (`source: model:<class>`) has the pack's own height. A key guided by another class's drawing
    (`source: drawing:<class>/<sheet>`: the promoted class of a pair) is meant to be that drawing's size: the height
    of the same key on that class's approved sheet. A sheet with such keys is sized by them alone (its model-guided
    keys are moves of the card's own pose: a kneeling shot on a standing model's cell)."""
    import json
    from pathlib import Path
    approved = Path(approved) if approved else Path(__file__).resolve().parent / "approved"
    figs = (lay.get("newclass") or {}).get("figures") or {}
    out = {}
    for x in lay["keys"]:
        src = str((figs.get(x) or {}).get("source") or "")
        if src.startswith("drawing:"):
            p = approved / src[8:].split("/")[0] / "hw" / "battle.json"
            h = (json.loads(p.read_text()).get("native_heights") or {}).get(x.lower()) if p.exists() else None
            if h:
                out[x] = int(h)
    return out or dict(lay.get("heights") or {})


FORWARD = 0.0     # hero_grip angles: 0 is screen-left, the way a hero faces: a long gun's muzzle


def judge(t: str, v: dict, base: dict, logs: list[str], near_px: float, iou_min: float) -> tuple[float, float | None, list[str], str | None]:
    """(angle, frac, fails, note) of group `t`'s copy read `v` of a key whose base read is `base` ({cell, angle}).
    The tip's end of a copy that shows no cyan is the reader's (hero_grip_rod.find `tip`: the base rod's end, a long
    gun's muzzle forward). A long gun is placed at the base body's fist, the forward hand: a read of its rear fist
    (under ARM_REAR along the rod) gives no place along the rod (the group's `mid` stands)."""
    ang, frac = float(v["angle"]), v["frac"]
    note = None
    if t in ARM_GROUPS:
        if frac is not None and frac < ARM_REAR and not v["drop"]:
            frac = None
        return ang, frac, [], "the arms differ from the base drawing: grips only, on the base body" + (
            "" if frac is not None or v["drop"] else " (the rear fist read: the group's mid)")
    fail = []
    if not v["drop"] and v.get("length", ROD_MIN) < ROD_MIN:
        # a few marker px only (a dull rod): no angle can be read from them; the figure is still checked
        ang, frac, note = float(base["angle"]), None, f"only {v['length']} px of rod read: the base rod's angle stands"
    if v["iou"] < iou_min:
        fail.append(f"IoU {v['iou']} < {iou_min}")
    dpx = float(np.hypot(v["x"] - base["cell"][0], v["y"] - base["cell"][1]))
    if not v["drop"] and dpx > near_px:
        fail.append(f"{dpx:.1f} px from the base rod's grip (max {near_px})")
    return ang, frac, fail, note


def selftest() -> list[str]:
    bad = []
    from gen import hero_grip_rod as GR
    lay = {"keys": ["A", "B", "C", "D"], "grips": {"A": "none", "B": "none", "C": "front", "D": "drop"},
           "newclass": {"figures": {"A": {"rod": "bow", "copies": ["longgun"]}, "B": {"rod": None}, "C": {"rod": "knife"}}}}
    if layout_grips(lay) != {"A": "front", "B": "none", "C": "front", "D": "drop"}:
        bad.append(f"layout_grips: {layout_grips(lay)}")
    lay["newclass"]["figures"]["A"]["angle"] = 90
    from gen import hero_hw_dual as DU
    bad += DU.selftest()
    if row_extras(lay) != {"key_copies": {"A": ["longgun"], "B": [], "C": []}, "rod_angles": {"A": 90.0}}:
        bad.append(f"row_extras: {row_extras(lay)}")
    import json, tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "h" / "hw").mkdir(parents=True)
        (Path(td) / "h" / "hw" / "battle.json").write_text(json.dumps({"native_heights": {"c": 61}}))
        lay2 = {"keys": ["A", "C"], "heights": {"A": 70}, "newclass": {"figures": {
            "A": {"source": "model:x"}, "C": {"source": "drawing:h/C"}}}}
        if guide_heights(lay2, td) != {"C": 61} or guide_heights({"keys": ["A"], "heights": {"A": 70}}, td) != {"A": 70}:
            bad.append(f"guide_heights: a drawing-guided key takes that drawing's height ({guide_heights(lay2, td)})")
    rgb = np.full((60, 60, 3), (255, 0, 255), np.uint8)
    bare = rgb.copy()
    rgb[10:50, 20:24] = (80, 192, 48)                   # a dull green rod, 112 from pure green
    rgb[10:14, 20:24] = (0, 255, 255)
    if marker_tol(rgb, bare) != 115.0:
        bad.append(f"marker_tol: a rod 112 off pure green ({marker_tol(rgb, bare)})")
    if not GR.masks(snap(rgb, 115.0))[0][20:40, 20:24].all() or GR.masks(rgb)[0][20:40, 20:24].any():
        bad.append("snap: the dull rod reads after the snap, not before")
    bare[30:34, 30:34] = (70, 200, 60)
    if marker_tol(rgb, bare) is not None:
        bad.append("marker_tol: a figure colour near the marker's makes no tolerance safe")
    bare[30:34, 30:34] = (100, 165, 60)                 # 148 off: only 115 and 125 stay clear of it by TOL_GUARD
    dull = rgb.copy()
    dull[30:50, 20:24] = (85, 188, 48)                  # half the rod 118 off: the widest safe tolerance, not None
    if marker_tol(rgb, bare) != 115.0 or marker_tol(dull, bare) != 125.0:
        bad.append(f"marker_tol: only the safe tolerances are tried ({marker_tol(rgb, bare)}, {marker_tol(dull, bare)})")
    ok = rgb.copy()
    ok[10:50, 20:24] = (20, 240, 20)
    if marker_tol(ok, rgb * 0 + 255) is not None:
        bad.append("marker_tol: a clean rod needs none")
    o = {"sha256": "a", "oversize": ["K"], "marker_tol": 125.0, "bare": {"sha256": "b", "key_scale": {"K": 1.02}},
         "rods": {"knife": {"sha256": "c", "marker_tol": 140.0}, "pole": {"sha256": "d", "marker_tol": 115.0}}}
    n = {"sha256": "a", "bare": {"sha256": "b"}, "rods": {"knife": {"sha256": "c"}, "pole": {"sha256": "d", "marker_tol": 125.0}}}
    if len(carry_hand_set(o, n, "t")) != 1 or n != o:
        bad.append(f"carry_hand_set: an unchanged render keeps its hand-set fields, a tolerance set by hand too ({n})")
    n = {"sha256": "x", "bare": {"sha256": "y"}, "rods": {"knife": {"sha256": "z"}}}
    if len(carry_hand_set(o, n, "t")) != 4 or n != {"sha256": "x", "bare": {"sha256": "y"}, "rods": {"knife": {"sha256": "z"}}}:
        bad.append("carry_hand_set: a changed render drops them, each named")
    v = {"angle": 180.0, "frac": 0.2, "drop": False, "iou": 0.5, "x": 30.0, "y": 30.0}
    a, f, fails, note = judge("longgun", v, {"cell": [10.0, 10.0], "angle": 90.0}, [], 7.0, 0.8)
    if fails or a != 180.0 or f is not None or "grips only" not in (note or ""):
        bad.append(f"judge: a long gun's copy is never refused for its figure; a rear fist gives no frac ({fails}, {f}, {note})")
    if judge("longgun", {**v, "frac": 0.6}, {"cell": [10.0, 10.0], "angle": 90.0}, [], 7.0, 0.8)[1] != 0.6:
        bad.append("judge: a long gun's forward fist keeps its place along the rod")
    a, f, fails, note = judge("knife", {**v, "iou": 0.95, "x": 10.5, "y": 10.0}, {"cell": [10.0, 10.0], "angle": 20.0}, [], 7.0, 0.8)
    if fails or a != 180.0 or f != 0.2:
        bad.append(f"judge: a knife copy on the base figure keeps its own angle ({a}, {f}, {fails})")
    a, f, fails, note = judge("knife", {**v, "iou": 0.95, "x": 10.5, "y": 10.0, "length": 1.5, "angle": 39.0},
                              {"cell": [10.0, 10.0], "angle": 90.0}, [], 7.0, 0.8)
    if fails or a != 90.0 or f is not None or not note:
        bad.append(f"judge: a rod of a few px gives no angle ({a}, {f}, {note})")
    if not judge("knife", v, {"cell": [10.0, 10.0], "angle": 180.0}, [], 7.0, 0.8)[2]:
        bad.append("judge: a knife copy with another figure is refused")
    return bad
