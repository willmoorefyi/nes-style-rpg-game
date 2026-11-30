"""PT3's gate selftests (docs/PLAYTEST_PT3_PLAN.md items 2-3), run by `selftest_gates.py` on the composed world:

- R2: a ford planted on dry grass (no water on either pair of flanks) fails `fords`;
- R3: a straight 2x20 rock rectangle planted on open grass fails `ranges` (its straight edges and its one width),
  and the composed world's ranges pass.
"""
from __future__ import annotations

import numpy as np

from worldgen import gates_fords, gates_ranges


def _open(g: np.ndarray, w: int, h: int) -> tuple[int, int]:
    """The first (x, y), row-major, whose w x h box is all grass `.`."""
    grass = (g == ".").astype(np.int32)
    s = np.pad(grass.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    tot = s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]
    y, x = map(int, np.argwhere(tot == w * h)[0])
    return x, y


def pt3_cases(g, meta, case) -> None:
    dry = (g == ".") & np.logical_and.reduce([np.roll(g, s, a) == "." for s in (1, -1) for a in (0, 1)])
    (y, x), h = map(int, np.argwhere(dry)[0]), g.copy()   # R2: a ford planted on dry grass fails `fords`
    h[y, x] = "="
    r = gates_fords.fords(h, meta)
    case(f"fords: a dry-flanked ford at ({x}, {y}) fails", not r["ok"] and r["bad"] == [(x, y)], f"{r['why'][:1]}")
    routes = gates_ranges.route_cells(meta)
    ok = gates_ranges.ranges(g, meta["range_zone"], routes)["ok"]
    x, y = _open(g, 22, 4)                   # R3: a straight 2x20 rectangle of rock inside a grass box
    h, zone = g.copy(), meta["range_zone"].copy()
    h[y + 1:y + 3, x + 1:x + 21] = "m"
    zone[y + 1:y + 3, x + 1:x + 21] = True
    r = gates_ranges.ranges(h, zone, routes)
    case(f"ranges: the world's ranges pass; a straight 2x20 rectangle at ({x + 1}, {y + 1}) fails (edges and width)",
         ok and not r["ok"] and any(e["len"] == 20 for e in r["edges"]) and bool(r["widths"]), f"{r['why'][:1]}")
