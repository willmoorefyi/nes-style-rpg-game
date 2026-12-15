"""Pass HW-S (sword hold, WP1): the pixel rules of the grip record (oracle design section 2, steps 2, 3 and 5).

A library of hero_hw_grip.py; no file access. Coordinates are native px in the 80 x 80 cell, origin top-left, a px
centre at +0.5 (as hero_hand.py). Angles are in the blade convention: 0 = screen-left, 90 = up, 180 = right, 270 = down.

  hand_mask(cell, cols)      (raw, mask): the hand-colour px (hero_hand._mask) and the same dilated 1 px (8-way) inside
                             the opaque body, so dither holes and the outline ring belong to the fist
  snap(mask, seed)           step 2: the centroid of the mask px within R_SNAP of the seed, iterated to a fixed
                             point, then centred on the fist (_centre)
  box_of(raw, fist)          step 3: the tight box of the hand-colour px within R_NEAR of the fist, each side clamped
                             to SIDE
  candidate(cell, cols, seed)  steps 2 and 3 with the record's fields (fist, box, px, fill, the "open?" flag) and
                             mech(): the mechanical forearm of hero_hand.settle
  over_mask(cell, cols, box, extra, fist)  section 4's fist mask: the px of `mask` inside the box grown 1 px (with
                             `fist`, ruling R11: only the piece on the fist centre), plus the opaque px of every
                             `over_extra` rect
  fore_of(arrow) / arrow_of(fore)   the labeller's arrow number (1..16, the direction fist -> elbow) and `fore`
"""
from __future__ import annotations

import math

import numpy as np

from gen import hero_hand as HH

R_SNAP = 3.5        # native px round the seed whose mask px give the centroid
R_NEAR = 5.0        # native px round the fist: the px that must number MIN_NEAR, and the px the box is fitted to
MIN_NEAR = HH.MIN_PX  # 8: fewer mask px within R_NEAR is no hand
MAX_OFF = 3.0       # native px the fixed point may sit from its seed
ROUNDS = 6
CENTRE_MAX = 2.0    # native px the fist's centre may sit from step 2's fixed point
SIDE = (4, 9)       # a fist box's side, px
MIN_FILL = 0.45     # a box emptier than this is flagged "open?"
ARROWS = 16
STEP = 360.0 / ARROWS


def hand_mask(cell: np.ndarray, cols) -> tuple[np.ndarray, np.ndarray]:
    raw = HH._mask(cell, cols)
    grown = raw.copy()
    for dy in (-1, 0, 1):               # 8-way dilation by 1 px, without wrapping at the cell's edge
        for dx in (-1, 0, 1):
            ys = slice(max(dy, 0), raw.shape[0] + min(dy, 0))
            xs = slice(max(dx, 0), raw.shape[1] + min(dx, 0))
            yd = slice(max(-dy, 0), raw.shape[0] + min(-dy, 0))
            xd = slice(max(-dx, 0), raw.shape[1] + min(-dx, 0))
            grown[yd, xd] |= raw[ys, xs]
    return raw, grown & (cell[..., 3] > 0)


def _near(mask: np.ndarray, pt, r: float) -> tuple[np.ndarray, np.ndarray]:
    ys, xs = np.nonzero(mask)
    sel = (xs + 0.5 - pt[0]) ** 2 + (ys + 0.5 - pt[1]) ** 2 <= r * r
    return xs[sel], ys[sel]


def half(v: float) -> float:
    """`v` on the record's 0.5 px grid."""
    return math.floor(v * 2 + 0.5) / 2


def snap(mask: np.ndarray, seed) -> dict:
    """{ok, fist [x, y] (unrounded), near, moved, why}: step 2, then the centre (below). Both rejects read step 2's
    fixed point."""
    p = (float(seed[0]), float(seed[1]))
    for _ in range(ROUNDS):
        xs, ys = _near(mask, p, R_SNAP)
        if not len(xs):
            return {"ok": False, "why": f"no hand px within {R_SNAP} px"}
        q = (float(xs.mean()) + 0.5, float(ys.mean()) + 0.5)
        step, p = math.dist(p, q), q
        if step < 0.05:
            break
    near = int(len(_near(mask, p, R_NEAR)[0]))
    moved = round(math.dist(p, seed), 2)
    if near < MIN_NEAR:
        return {"ok": False, "why": f"{near} hand px within {R_NEAR} px (under {MIN_NEAR})", "near": near}
    if moved > MAX_OFF:
        return {"ok": False, "why": f"the fixed point is {moved} px from the seed (over {MAX_OFF})", "moved": moved}
    return {"ok": True, "fist": list(_centre(mask, p)), "near": near, "moved": moved}


def _centre(mask: np.ndarray, p: tuple[float, float]) -> tuple[float, float]:
    """Not in the design: the fixed point `p` centred on the fist, by the same iteration over the mask px within
    R_NEAR (the px the 8 px rule counts), never over CENTRE_MAX px from `p` (a sleeve or cloth of the hand's colour
    would pull it along). A fist is wider than the R_SNAP window, so every point within about 1 px of its centre is a
    fixed point of step 2 and one fist gave another centre per seed. Measured on the keys' 238 sword placements,
    seeds jittered 1.5 px: the centres of one fist spread 1.78 px at the median before, 0.21 after, and the centre
    sits 1.12 px from its box's middle before, 0.57 after."""
    c = p
    for _ in range(ROUNDS):
        xs, ys = _near(mask, c, R_NEAR)
        q = (float(xs.mean()) + 0.5, float(ys.mean()) + 0.5)
        if math.dist(q, p) > CENTRE_MAX:
            break
        step, c = math.dist(c, q), q
        if step < 0.05:
            break
    return c


def _clamp_side(lo: int, hi: int, c: float, size: int) -> tuple[int, int]:
    """The inclusive span lo..hi brought to SIDE px: a long one cut to the SIDE[1] px round `c`, kept inside itself; a
    short one grown to SIDE[0] px round `c`, kept inside the cell."""
    n = hi - lo + 1
    if n > SIDE[1]:
        a = min(max(int(math.floor(c - SIDE[1] / 2)), lo), hi - SIDE[1] + 1)
        return a, a + SIDE[1] - 1
    if n < SIDE[0]:
        a = min(max(int(math.floor(c - SIDE[0] / 2)), 0), size - SIDE[0])
        return a, a + SIDE[0] - 1
    return lo, hi


def box_of(raw: np.ndarray, fist) -> tuple[list[int], list[int]]:
    """([x0, y0, x1, y1] inclusive, the tight box's [w, h] before the clamp): step 3."""
    xs, ys = _near(raw, fist, R_NEAR)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    sides = [x1 - x0 + 1, y1 - y0 + 1]
    x0, x1 = _clamp_side(x0, x1, fist[0], raw.shape[1])
    y0, y1 = _clamp_side(y0, y1, fist[1], raw.shape[0])
    return [x0, y0, x1, y1], sides


def fore_of(arrow: int) -> float:
    """`fore` (elbow -> fist) for the labeller's arrow (fist -> elbow): the arrow's direction + 180."""
    return ((arrow - 1) * STEP + 180.0) % 360.0


def arrow_of(fore: float) -> int:
    return int(round(((fore + 180.0) % 360.0) / STEP)) % ARROWS + 1


def arrow_vec(arrow: int) -> tuple[float, float]:
    """The screen vector (x right, y down) of arrow `arrow`: arrow 1 points screen-left, 5 up, 9 right, 13 down."""
    t = math.radians((arrow - 1) * STEP)
    return -math.cos(t), -math.sin(t)


def mech(cell: np.ndarray, cols, fist) -> dict:
    """hero_hand.settle's reading of the hand at `fist`: its forearm line (mod 180) and, where the patch has an axis,
    `fore` on the arrow grid (from the patch's far end to the fist). A hint for the solver and the adjudicator; the
    record's `fore` is the labellers'."""
    with np.errstate(all="ignore"):     # numpy's matmul warns on the degenerate axes hero_hand._distal meets
        h = HH.settle(cell, fist, cols)
    if not h.get("ok") or h.get("forearm") is None:
        return {"forearm": None, "fore": None}
    vx, vy = fist[0] - h["prox"][0], fist[1] - h["prox"][1]
    if math.hypot(vx, vy) < 2.0:        # the patch is the fist alone: a line, no direction
        return {"forearm": h["forearm"], "fore": None}
    fore = math.degrees(math.atan2(-vy, -vx)) % 360.0
    return {"forearm": h["forearm"], "fore": (round(fore / STEP) % ARROWS) * STEP}


def candidate(cell: np.ndarray, cols, seed, masks=None, mech_too: bool = True) -> dict:
    """Steps 2 and 3 from `seed`: {ok, fist (0.5 grid), box, px, fill, raw [w, h], open, moved, mech} or {ok: False,
    why}. `px` counts the hand-colour px inside the box (not the dilated ones); `fill` is px over the box's area;
    `open`: the "open?" flag of step 5 (fill under MIN_FILL, or a tight side over SIDE[1] before the clamp)."""
    raw, mask = masks if masks is not None else hand_mask(cell, cols)
    s = snap(mask, seed)
    if not s["ok"]:
        return s
    if not len(_near(raw, s["fist"], R_NEAR)[0]):
        return {"ok": False, "why": f"no hand-colour px within {R_NEAR} px of the fixed point"}
    # Assumption (measured on the 12 classes, 226 placements): the box is fitted to the hand-colour px, not to the
    # dilated mask. On the dilated mask 203 boxes reach the 9 px cap and 100 exceed it, so step 5's "side over 9 px"
    # flag would mean nothing; on the hand-colour px the sides are 6 to 10 px and the fill's median is 0.61, the
    # design's own example (an 8 x 8 box holding 34 px). Section 4 takes the ring back in: its mask is cut from the
    # box grown 1 px.
    box, sides = box_of(raw, s["fist"])
    x0, y0, x1, y1 = box
    px = int(raw[y0:y1 + 1, x0:x1 + 1].sum())
    fill = round(px / ((x1 - x0 + 1) * (y1 - y0 + 1)), 3)
    fist = [half(s["fist"][0]), half(s["fist"][1])]
    return {"ok": True, "fist": fist, "box": box, "px": px, "fill": fill, "raw": sides,
            "open": bool(fill < MIN_FILL or max(sides) > SIDE[1]), "moved": s["moved"],
            **({"mech": mech(cell, cols, fist)} if mech_too else {})}


def over_mask(cell: np.ndarray, cols, box, extra=(), fist=None) -> np.ndarray:
    """Section 4: the opaque body px inside `box` grown 1 px that are hand-colour px or touch one (8-way), plus the
    opaque px inside each `over_extra` rect ([x0, y0, x1, y1], inclusive). Ruling R11 (WP5b): with the fist centre
    `fist`, only the fist's own piece of the box's px (hero_hw_blade.fist_piece, the atlas cutter's rule)."""
    _raw, mask = hand_mask(cell, cols)
    out = np.zeros(mask.shape, bool)
    if box is not None:
        x0, y0, x1, y1 = box
        out[max(y0 - 1, 0):y1 + 2, max(x0 - 1, 0):x1 + 2] = mask[max(y0 - 1, 0):y1 + 2, max(x0 - 1, 0):x1 + 2]
        from gen import hero_hw_blade as HB
        out = HB.fist_piece(out, fist)
    op = cell[..., 3] > 0
    for r in extra:
        x0, y0, x1, y1 = r["rect"] if isinstance(r, dict) else r
        out[y0:y1 + 1, x0:x1 + 1] |= op[y0:y1 + 1, x0:x1 + 1]
    return out
