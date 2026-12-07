"""Pass CS (docs/CLASSIC_SITES_PLAN.md 7.2 item 1): pick a world door's cell on the composed ground. `nearest` finds
the cell of the wanted ground nearest a hint that is open on all four sides (the `_boulders` rule for open ground);
`rock_door` finds a walkable cell beside a rock face (the rock-door rule: the object's art covers rock, no ground is
written). Act 1's sites are pinned by hand (`a1/world_a1_sites.py`); later regions use these helpers."""
from __future__ import annotations

import numpy as np

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def nearest(g: np.ndarray, hint: tuple[int, int], ground: str = ".", radius: int = 12,
            taken: set | None = None) -> tuple[int, int] | None:
    taken = taken or set()
    hx, hy = hint
    best = None
    for y in range(max(0, hy - radius), min(g.shape[0], hy + radius + 1)):
        for x in range(max(0, hx - radius), min(g.shape[1], hx + radius + 1)):
            if g[y, x] != ground or (x, y) in taken:
                continue
            if not all(0 <= x + dx < g.shape[1] and 0 <= y + dy < g.shape[0] and g[y + dy, x + dx] == ground
                       for dx, dy in DIRS):
                continue
            d = (x - hx) ** 2 + (y - hy) ** 2
            if best is None or d < best[0]:
                best = (d, (x, y))
    return best[1] if best else None


def rock_door(g: np.ndarray, hint: tuple[int, int], walk: np.ndarray, radius: int = 10) -> tuple[int, int] | None:
    """The walkable cell nearest the hint with rock (`m`) directly north of it."""
    hx, hy = hint
    best = None
    for y in range(max(1, hy - radius), min(g.shape[0], hy + radius + 1)):
        for x in range(max(0, hx - radius), min(g.shape[1], hx + radius + 1)):
            if walk[y, x] and g[y - 1, x] == "m":
                d = (x - hx) ** 2 + (y - hy) ** 2
                if best is None or d < best[0]:
                    best = (d, (x, y))
    return best[1] if best else None
