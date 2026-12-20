"""Pass RA, E14 (docs/REMIX_ATTACK_PLAN.md 6): what `hero_hw.py cut` measures on a new class's renders (the recipe
form is hero_hw_newclass.py): the class's size against the model the pack's guides were drawn from, a key's fit in
the cell, the hand colours' mask, a rod grip's place in its fist and the layer of a held weapon.

Size ("resize, never reject a pose only for size"): sheet A sets the class's scale, the guide's scale times the
median of its keys' heights over the model's (`layout.model_heights`); a sheet drawn more than SHEET_TOL off that is
sized on its own; a key that still leaves the cell is sized down, at most FIT_MAX. A pack with no model heights (its
guide is another class's drawing) is sized so sheet A's tallest key stands in the cell.
Layer: a rod drawn over the figure for Z_FRONT native px or more (or for Z_SOME, when none of it is hidden behind the
figure) is held in front (the fist patch over the weapon); any other rod (clear of the figure, or passing behind it:
a painted shield) is behind the body.
"""
from __future__ import annotations

import numpy as np

Z_FRONT = 4.0       # native px of rod drawn over the figure that make a hold `front`
Z_SOME = 2.0        # ... or this many, when more of the rod is over the figure than hidden behind it
SHEET_TOL = 0.06    # a sheet whose keys are this far off sheet A's size against the model is sized on its own
FIT_MAX = 1.10      # the most a single key is sized down to fit the cell
FIST_R = 3.5        # native px: half a drawn fist along the rod (a bare fist of these sheets is 7-10 px)
SLIDE_MAX = 12.0    # native px the hand-coloured run is followed either way from the grip


def _ratio(body: dict, lay: dict, k: float) -> tuple[float, int] | None:
    """(the median of the keys' native heights at `k` over the model's heights, the number of keys), or None."""
    mh = lay.get("model_heights") or {}
    rs = [float(np.ptp(np.nonzero(body[x].any(1))[0]) + 1) / k / float(mh[x]) for x in lay["keys"] if mh.get(x)]
    return (float(np.median(rs)), len(rs)) if rs else None


def class_scale(guide_k: float, body: dict, lay: dict, k: float, why: str, foot: int | None = None) -> tuple[float, str]:
    """The class's render px per native px, from sheet A: the guide's scale times the median of its keys' heights
    over the model's (the guide is made of the model's cells, so the figures are meant to be the model's size; the
    median lets a key of the card's own pose differ). Without `model_heights` (a pack whose guide is another class's
    drawing: the promoted class of a pair): hero_hw's own rule (`k`, `why`), sized down so sheet A's tallest key
    stands in the cell (rows 1..foot - 1)."""
    r = _ratio(body, lay, guide_k)
    if r is None:
        hs = {x: float(np.ptp(np.nonzero(body[x].any(1))[0]) + 1) / k / (foot - 1) for x in lay["keys"]} if foot else {}
        x = max(hs, key=hs.get) if hs else None
        if x is None or hs[x] <= 1.0:
            return k, why
        return k * hs[x] * 1.002, f"{why}, sized x{1 / hs[x]:.3f} so sheet A's tallest key ({x}) stands in the cell"
    return guide_k * r[0], f"the model's heights (the median of {r[1]} keys: x{r[0]:.3f} the guide's scale)"


def sheet_scale(k: float, body: dict, lay: dict, why: str) -> tuple[float, str]:
    r = _ratio(body, lay, k)
    if r is None or abs(r[0] - 1.0) <= SHEET_TOL:
        return k, why + (f" (its keys x{r[0]:.3f} the model's heights)" if r else "")
    return k * r[0], f"the sheet's own size: its keys are x{r[0]:.3f} sheet A's against the model"


def fit_key(m: np.ndarray, k: float, cell, foot: int) -> float:
    """The factor (>= 1) a key's render px per native px grows by so the figure fits the cell: its height within rows
    1..foot, its width within columns 1..cell - 2, less the outline ring."""
    ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    h, w = (ys[-1] - ys[0] + 1) / k, (xs[-1] - xs[0] + 1) / k
    f = max(h / (foot - 1), w / (cell[0] - 4))     # hero_hw's cut may ink a 1 px ring round a light edge
    return f * 1.002 if f > 1.0 else 1.0


def hand_mask(raw: np.ndarray, body: np.ndarray, rec: dict) -> np.ndarray:
    """The figure px of a render whose nearest palette colour is one of the class's hand colours."""
    from gen import monster_sheet_cut as C
    pal = np.array(rec["palette"], np.uint8)
    idx = [i for i, c in enumerate(pal.tolist()) if c in [list(h) for h in rec["hand_colours"]]]
    return body & np.isin(C.labels_of(raw, pal), idx)


def line_slide(cell: np.ndarray, at, u, cols) -> float:
    """How far (native px along `u`, the rod's direction toward its tip) a rod grip moves to sit in its fist: the fist
    is the run of hand-coloured px on the rod's line that holds the grip (or starts within 2 px of it); the grip goes
    FIST_R px in from the run's tip-side end, or to the run's middle when the run is shorter than a fist. 0.0 when the
    line meets no hand px there."""
    from gen import hero_hand as HH
    m = HH._mask(cell, cols)
    h, w = m.shape

    def on(s: float) -> bool:
        x, y = int(at[0] + u[0] * s), int(at[1] + u[1] * s)
        return 0 <= x < w and 0 <= y < h and bool(m[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any())
    start = next((s for s in (0.0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5, 2.0, -2.0) if on(s)), None)
    if start is None:
        return 0.0
    hi = lo = start
    while hi - start < SLIDE_MAX and on(hi + 0.5):
        hi += 0.5
    while start - lo < SLIDE_MAX and on(lo - 0.5):
        lo -= 0.5
    return round(float(hi - min(FIST_R, (hi - lo) / 2)), 2)


def layer(over_len: float | None, behind: float | None = 0.0) -> str:
    """`front` when the rod is drawn over the figure for Z_FRONT native px or more, or for Z_SOME and more than it is
    hidden behind the figure (a short crossing in front of a crest or a shoulder); else `back`."""
    o, b = over_len or 0.0, behind or 0.0
    return "front" if o >= Z_FRONT or (o >= Z_SOME and o > b) else "back"


def own_group(grip: dict, read: dict) -> dict:
    """The hold-group entry (hero_hw_types `types[group]`) of a key whose ROD DRAWING holds another group's rod than
    the class's base (a move of that group, e.g. a spear move of a sword class): the drawing's own angle, length and
    layer; the fist's place along the rod unless the rod ends in the fist (the group's `mid` then)."""
    frac = read.get("frac")
    return {"angle": grip["angle"], "rel": 0.0, "rod_length": read["length"],
            "frac": None if frac in (0.0, 1.0, None) and not read.get("gaps") else frac, "z": grip["z"]}


def selftest() -> list[str]:
    bad = []
    c = np.zeros((40, 40, 4), np.uint8)
    c[10:20, 5:15] = (240, 180, 140, 255)            # a fist 10 px tall; a rod comes up into its bottom edge at y 20
    if abs(line_slide(c, [10.0, 19.0], (0.0, 1.0), [[240, 180, 140]]) - (-2.5)) > 1.01:
        bad.append(f"line_slide: a grip at the fist's edge goes FIST_R in ({line_slide(c, [10.0, 19.0], (0.0, 1.0), [[240, 180, 140]])})")
    if line_slide(c, [30.0, 30.0], (0.0, 1.0), [[240, 180, 140]]) != 0.0:
        bad.append("line_slide: no hand px on the line")
    if layer(1.9) != "back" or layer(4.0) != "front" or layer(None) != "back" or layer(2.5) != "front" \
            or layer(2.5, 13.0) != "back":
        bad.append("layer")
    b = {"A": np.zeros((400, 100), bool), "B": np.zeros((400, 100), bool)}
    b["A"][10:310] = True
    b["B"][10:390] = True                            # 95 native px at k 4: 1.267x the 75 rows of the cell
    k2, _why = class_scale(4.0, b, {"keys": ["A", "B"]}, 4.0, "guide scale", foot=76)
    if abs(k2 - 4.0 * 95 / 75 * 1.002) > 1e-6 or class_scale(4.0, {"A": b["A"]}, {"keys": ["A"]}, 4.0, "w", foot=76)[0] != 4.0:
        bad.append(f"class_scale without model heights: {k2}")
    return bad
