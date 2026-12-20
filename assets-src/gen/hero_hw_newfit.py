"""Pass RA, E14 (docs/REMIX_ATTACK_PLAN.md 6): what `hero_hw.py cut` measures on a new class's renders (the recipe
form is hero_hw_newclass.py): the class's size against the model the pack's guides were drawn from, a key's fit in
the cell, the hand colours' mask, a rod grip's place in its fist and the layer of a held weapon.

Size ("resize, never reject a pose only for size"): sheet A sets the class's scale, the guide's scale times the
median of its keys' heights over the model's (`layout.model_heights`); a sheet drawn more than SHEET_TOL off that is
sized on its own; a key that still leaves the cell is sized down, at most FIT_MAX.
Layer: a rod drawn over the figure for Z_FRONT native px or more is held in front (the fist patch over the weapon);
any other rod (clear of the figure, or passing behind it: a painted shield) is behind the body.
"""
from __future__ import annotations

import numpy as np

Z_FRONT = 4.0       # native px of rod drawn over the figure that make a hold `front`
SHEET_TOL = 0.06    # a sheet whose keys are this far off sheet A's size against the model is sized on its own
FIT_MAX = 1.10      # the most a single key is sized down to fit the cell
FIST_R = 3.5        # native px: half a drawn fist along the rod (a bare fist of these sheets is 7-10 px)
SLIDE_MAX = 12.0    # native px the hand-coloured run is followed either way from the grip


def _ratio(body: dict, lay: dict, k: float) -> tuple[float, int] | None:
    """(the median of the keys' native heights at `k` over the model's heights, the number of keys), or None."""
    mh = lay.get("model_heights") or {}
    rs = [float(np.ptp(np.nonzero(body[x].any(1))[0]) + 1) / k / float(mh[x]) for x in lay["keys"] if mh.get(x)]
    return (float(np.median(rs)), len(rs)) if rs else None


def class_scale(guide_k: float, body: dict, lay: dict, k: float, why: str) -> tuple[float, str]:
    """The class's render px per native px, from sheet A: the guide's scale times the median of its keys' heights
    over the model's (the guide is made of the model's cells, so the figures are meant to be the model's size; the
    median lets a key of the card's own pose differ). Without `model_heights`: hero_hw's own rule (`k`, `why`)."""
    r = _ratio(body, lay, guide_k)
    if r is None:
        return k, why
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


def layer(over_len: float | None) -> str:
    return "front" if over_len is not None and over_len >= Z_FRONT else "back"


def selftest() -> list[str]:
    bad = []
    c = np.zeros((40, 40, 4), np.uint8)
    c[10:20, 5:15] = (240, 180, 140, 255)            # a fist 10 px tall; a rod comes up into its bottom edge at y 20
    if abs(line_slide(c, [10.0, 19.0], (0.0, 1.0), [[240, 180, 140]]) - (-2.5)) > 1.01:
        bad.append(f"line_slide: a grip at the fist's edge goes FIST_R in ({line_slide(c, [10.0, 19.0], (0.0, 1.0), [[240, 180, 140]])})")
    if line_slide(c, [30.0, 30.0], (0.0, 1.0), [[240, 180, 140]]) != 0.0:
        bad.append("line_slide: no hand px on the line")
    if layer(3.9) != "back" or layer(4.0) != "front" or layer(None) != "back":
        bad.append("layer")
    return bad
