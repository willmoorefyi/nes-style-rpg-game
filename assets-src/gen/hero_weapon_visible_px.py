"""Pass HW rule H9: the px count of hero_weapon_visible.py `visible`, for a weapon drawn as one sprite or as pieces
(a two-piece weapon: hero_hw_chain.pieces). Pure but for numpy.

A px of the weapon counts as shown where it reads as the weapon: not under the fist (within `fist_r` of the grip),
and, for a piece drawn behind the body, not under the body's opaque px nor, when it is one of the weapon's own dark
outline px, on the 1-px ring round the body's silhouette (there it merges into the body's outline). A piece in front
is wholly shown but for the fist. The weapon's px are the union of its pieces' (a link over the stick counts once).
"""
from __future__ import annotations

import numpy as np

CELL = 80


def shown(parts: list, body, grip: dict, fist_r: float, dark: int) -> tuple[int, int] | None:
    """(shown px, weapon px) of `parts` [(RGBA image, (x, y) top-left in the cell's native px, z, kind)] against
    `body` (the frame's cell), held at `grip` ({x, y}); None when the parts have no px."""
    x0 = min(0, *(x for _im, (x, _y), *_ in parts))
    y0 = min(0, *(y for _im, (_x, y), *_ in parts))
    x1 = max(CELL, *(x + im.width for im, (x, _y), *_ in parts))
    y1 = max(CELL, *(y + im.height for im, (_x, y), *_ in parts))
    ba = np.zeros((y1 - y0, x1 - x0), dtype=bool)
    ba[-y0:CELL - y0, -x0:CELL - x0] = np.asarray(body.getchannel("A")) > 0
    ring = ba.copy()                                      # the body and the 1-px ring round its silhouette (8-way)
    ring[1:] |= ba[:-1]
    ring[:-1] |= ba[1:]
    ring[:, 1:] |= ring[:, :-1].copy()
    ring[:, :-1] |= ring[:, 1:].copy()
    yy, xx = np.mgrid[y0:y1, x0:x1]
    fist = (xx + 0.5 - grip["x"]) ** 2 + (yy + 0.5 - grip["y"]) ** 2 <= fist_r ** 2
    vis, tot = np.zeros_like(ba), np.zeros_like(ba)
    for im, (x, y), z, *_ in parts:
        at = (slice(y - y0, y - y0 + im.height), slice(x - x0, x - x0 + im.width))
        a = np.asarray(im.getchannel("A")) > 0
        tot[at] |= a
        show = a & ~fist[at]
        if z != "front":
            outline = np.asarray(im.convert("RGB")).max(axis=2) < dark      # the weapon's own outline px
            show &= ~ba[at] & ~(ring[at] & outline)
        vis[at] |= show
    return (int(vis.sum()), int(tot.sum())) if tot.any() else None
