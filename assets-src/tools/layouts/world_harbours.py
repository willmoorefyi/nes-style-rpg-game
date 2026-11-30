"""PT3 R4 (docs/PLAYTEST_PT3_PLAN.md item 7, Rev 2 R4, Rev 2.1): the harbour of every dock, the table the stamp
`worldgen/harbour.py` draws (right after `stamps.docks`) and the harbours' dressing.

Each record is relative to its dock's stamped cell (the region spec's dock cell; Pravoka's is act 1's PRAVOKA_DOCK).
The bay is carved toward the town (Crescent's beside it, south of the icon; the Frost Shore's toward the Rime Gorge's
mouth, its north wall the tarn's shore): 3 wide, 4 deep, its mouth on the sea, a cobble quay round its head, a
2-cell plank pier from the head into the bay; the canonical berth (the dock's new x, y) is beside the head quay.
Pravoka's harbour is drawn by hand in act 1's template (`a1/world_a1_pins.py`, inside KEEP_RECTS["pravoka"]) to the
same pattern, and its mooring posts are act 1's pins.

`content` dresses every stamped harbour: a mooring post (`dock_post`, on the water, not blocking) at each end of its
mouth, and a moored fishing boat (3x2, not blocking) on open water beside the mouth where one fits.
"""
from __future__ import annotations

import numpy as np

from worldgen.harbour import Harbour

HARBOURS = (
    Harbour("a1_pravoka", (-3, 0, 0, 2), "E", ((-3, 1), (-2, 1)), (0, 0), hand=True),
    Harbour("elf_port", (-1, 1, 1, 4), "N", ((0, 4), (0, 3)), (-1, 4)),
    Harbour("ert_dwarf", (-3, -1, 0, 1), "E", ((-3, 0), (-2, 0)), (-3, -1)),   # its mouth 3 wide (no inlet)
    Harbour("ert_melmond", (-4, -2, -1, 0), "E", ((-4, -1), (-3, -1)), (-4, -2)),   # the bay takes the pond's north
    Harbour("fir_crescent", (-4, 1, -1, 3), "E", ((-4, 2), (-3, 2)), (-4, 1), side_quay=("S",)),
    Harbour("fir_ice", (-2, 0, 1, 2), "W", ((1, 1), (0, 1)), (1, 0)),
)
BOAT = (3, 2)                                 # the fishing boat's cells (kit.LANDMARKS["fishing_boat"])
BOAT_REACH = 4                                # ... within this many cells of the mouth
BOAT_WATERLINE = 84                           # as Onrac's moored boat (WL)


def _boat_box(g: np.ndarray, r: dict, taken: set) -> tuple[int, int] | None:
    """The nearest 3x2 box of open Water beside the mouth (outside the bay and its mouth row, off every taken cell,
    a cell of open Water all round it), or None."""
    (x0, y0, x1, y1), mouth = r["rect"], set(map(tuple, r["cells"]))
    mx = sum(c[0] for c in r["bay"]) / len(r["bay"])
    my = sum(c[1] for c in r["bay"]) / len(r["bay"])
    best = None
    for y in range(y0 - BOAT_REACH - 2, y1 + BOAT_REACH + 2):
        for x in range(x0 - BOAT_REACH - 3, x1 + BOAT_REACH + 2):
            ring = [(x + i, y + j) for j in range(-1, BOAT[1] + 1) for i in range(-1, BOAT[0] + 1)]
            if any(c in mouth or c in taken or g[c[1] % g.shape[0], c[0] % g.shape[1]] != "o" for c in ring):
                continue
            d = (abs(x + 1 - mx) + abs(y + 0.5 - my), y, x)
            best = d if best is None or d < best else best
    return None if best is None else (best[2], best[1])


def content(g: np.ndarray, meta: dict, taken: set) -> list[dict]:
    """The dressing of every stamped harbour (act 1's Pravoka has its pins): posts at the mouth's ends, a boat."""
    out, used = [], set(taken)
    for r in meta["harbours"]:
        if next(h for h in HARBOURS if h.dock == r["dock"]).hand:
            continue
        cells = set(map(tuple, r["cells"]))
        mouth = [c for c in cells if c not in set(map(tuple, r["bay"])) and g[c[1], c[0]] == "o"
                 and c not in set(map(tuple, r["quay"]))]
        mouth.sort(key=lambda c: (c[1], c[0]))
        for x, y in (mouth[0], mouth[-1]):
            out.append({"type": "deco", "name": f"harbour_post_{r['dock']}", "parts": [["dock_post_icon_0_0"]],
                        "x": int(x), "y": int(y), "on_water": True, "block": False})
            used.add((x, y))
        box = _boat_box(g, r, used)
        if box:
            bx, by = box
            out.append({"type": "deco", "name": f"harbour_boat_{r['dock']}", "x": int(bx), "y": int(by),
                        "parts": [[f"fishing_boat_icon_{j}_{i}" for i in range(BOAT[0])] for j in range(BOAT[1])],
                        "on_water": True, "block": False, "waterline": BOAT_WATERLINE})
            used |= {(bx + i, by + j) for j in range(BOAT[1]) for i in range(BOAT[0])}
    return out
