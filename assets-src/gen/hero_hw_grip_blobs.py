"""Pass HW-S (sword hold, WP1): extra fist candidates found from the hand colours alone. A library of
hero_hw_grip_propose.py.

Not in the oracle design: its seeds (the sword's placement, the v3 label coordinates) give one point a key, so most
frames would offer the labeller no box for the second hand, and none on the real fist where today's placement is off
it (the thief's `defend`). Here every second hand-colour px seeds hero_hw_grip_snap.candidate; the fixed points are
ranked by how fist-like they are and the best fill a frame up to its room:
  sim    how close the box's mix of hand colours is to the class's own fists (the candidates the sword placement
         snapped to on its keys: `reference`)
  ext    the share of the ring 4.5 to 7.5 px round the fist that is empty: a fist ends a limb
  fill   hand-colour px over the box's area; an "open?" box, a box at the feet and a px count far from the class's
         fists lose points
Measured on the 12 classes by asking for the fist the sword placement snaps to, that key left out of the class's
model (226 keys): it is the first pick on 51 % of the keys, among the first three on 86 %, the first five on 93 %. So
the labeller may still find no box on a drawn hand:
it answers `box: "none"` with `vis: "full"`, `apply` flags it, and `propose --seeds` takes a point for it.
"""
from __future__ import annotations

import math

import numpy as np

from gen import hero_hw_grip_snap as GS

GRID = 2            # every GRID-th hand-colour px (x and y) is a seed
APART = 6.0         # native px between two blob candidates, and between one and a seeded candidate
RING = (4.5, 7.5)   # native px round the fist: the ring `ext` reads
FEET = 10           # a fist within this many rows of the soles is more likely a boot
W_OPEN, W_FEET, W_PX = 0.3, 0.5, 0.02


def _hist(cell: np.ndarray, cols, raw: np.ndarray, box) -> np.ndarray:
    """The share of each hand colour among the hand-colour px of `box`."""
    x0, y0, x1, y1 = box
    sub, rs = cell[y0:y1 + 1, x0:x1 + 1, :3], raw[y0:y1 + 1, x0:x1 + 1]
    h = np.array([((sub == np.asarray(c, np.uint8)).all(-1) & rs).sum() for c in cols], np.float64)
    return h / max(h.sum(), 1.0)


def reference(fists: list[tuple[np.ndarray, dict]], cols) -> dict | None:
    """The class's fist model from (cell, candidate) pairs: the mean colour mix and the median px count."""
    if not fists:
        return None
    hs = [_hist(cell, cols, GS.hand_mask(cell, cols)[0], c["box"]) for cell, c in fists]
    return {"hist": np.mean(hs, axis=0), "px": float(np.median([c["px"] for _cell, c in fists]))}


def _score(cell: np.ndarray, cols, raw: np.ndarray, c: dict, ref: dict | None, foot: int) -> float:
    fx, fy = c["fist"]
    yy, xx = np.mgrid[:cell.shape[0], :cell.shape[1]]
    d = np.hypot(xx + 0.5 - fx, yy + 0.5 - fy)
    ring = (d > RING[0]) & (d <= RING[1])
    s = float((cell[..., 3][ring] == 0).mean()) + c["fill"] - W_OPEN * c["open"] - W_FEET * (fy > foot - FEET)
    if ref:
        s += float(np.minimum(_hist(cell, cols, raw, c["box"]), ref["hist"]).sum()) - W_PX * abs(c["px"] - ref["px"])
    return s


def blobs(cell: np.ndarray, cols, masks, have: list[dict], ref: dict | None, room: int, foot: int) -> list[dict]:
    """Up to `room` new candidates (seed `blob`), the most fist-like first, none within APART px of one in `have`
    or of a better one."""
    if room <= 0:
        return []
    raw = masks[0]
    found: list[dict] = []
    ys, xs = np.nonzero(raw)
    for x, y in zip(xs.tolist(), ys.tolist()):
        if x % GRID or y % GRID:
            continue
        c = GS.candidate(cell, cols, (x + 0.5, y + 0.5), masks, mech_too=False)
        if c["ok"] and all(math.dist(c["fist"], d["fist"]) >= GS.R_SNAP for d in found):
            found.append(c)
    found.sort(key=lambda c: (-_score(cell, cols, raw, c, ref, foot), c["fist"]))
    out: list[dict] = []
    for c in found:
        if len(out) == room:
            break
        if all(math.dist(c["fist"], d["fist"]) >= APART for d in have + out):
            c.pop("ok")
            moved = c.pop("moved")
            c["mech"] = GS.mech(cell, cols, c["fist"])
            out.append({**c, "seeds": [{"from": "blob", "at": list(c["fist"]), "moved": moved}]})
    return out
