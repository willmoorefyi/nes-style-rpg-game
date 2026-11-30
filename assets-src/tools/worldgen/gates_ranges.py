"""PT3 R3 (docs/PLAYTEST_PT3_PLAN.md item 3): the gated `ranges` line on the composed ground.

A mountain range must read as a massif, not a ribbon or a rectangle (the playtest's straight act-1 walls). Over the
Mountain `m` cells of the ranges (the `zone`: `world.py` passes `meta["range_zone"]`, every massif line's cells,
every wall's or barrier's forced band and every gorge's bank; None = the whole map):

- **straight edges:** no boundary between `m` and non-`m` (any other legend char, the map's outside counted as
  non-`m`) runs straight along one row or one column for more than `EDGE_MAX` (8) cells: for the top edges, the cells
  of a row whose north neighbour is not `m`, in consecutive columns (and likewise bottom, west and east);
- **uniform width:** no range keeps one width for more than `WIDTH_MAX` (10) cells: a chain of horizontal `m` runs in
  consecutive rows, each overlapping the one before and all of one length (a north-south ribbon, warped or not),
  longer than 10 rows fails, and so does the transposed chain of vertical runs in consecutive columns (an east-west
  ribbon).

The measures read the whole map's `m` (a zone's border is no edge); a run counts only on its cells inside the zone
(an edge) or when its first run starts inside it (a width). `water` (a boolean mask) drops the edges facing it:
`world.py` passes the pinned canoe routes' cells, so a gorge's rock bank facing its straight pinned river (NW2's
design, the route never moves) is not counted; its outer edge is. Outside the zone (NW's generated relief: the
ridges' and cones' own mountains) the same measures are reported, not gated (`outside`).
"""
from __future__ import annotations

import numpy as np

EDGE_MAX = 8                                 # the longest straight m / non-m edge allowed (cells)
WIDTH_MAX = 10                               # the longest run of one range width allowed (cells)


def _runs(row: np.ndarray) -> list[tuple[int, int]]:
    """(start, length) of each run of True in a 1-D bool array."""
    d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return [(int(s), int(e - s)) for s, e in zip(starts, ends)]


def straight_edges(m: np.ndarray, limit: int = EDGE_MAX, water: np.ndarray | None = None,
                   zone: np.ndarray | None = None) -> list[dict]:
    """Every straight m / non-m edge run over `limit` cells inside `zone`: {side, x, y (its first cell), len},
    row-major per side; an edge whose outside cell is in `water` is not an edge."""
    pad = np.pad(m, 1, constant_values=False)
    wp = np.pad(np.zeros(m.shape, bool) if water is None else water, 1, constant_values=False)
    c = pad[1:-1, 1:-1] & (np.ones(m.shape, bool) if zone is None else zone)
    sides = {"N": c & ~pad[:-2, 1:-1] & ~wp[:-2, 1:-1], "S": c & ~pad[2:, 1:-1] & ~wp[2:, 1:-1],
             "W": c & ~pad[1:-1, :-2] & ~wp[1:-1, :-2], "E": c & ~pad[1:-1, 2:] & ~wp[1:-1, 2:]}
    out = []
    for side, e in sides.items():
        along_x = side in "NS"
        lines = e if along_x else e.T
        for i, line in enumerate(lines):
            for s, n in _runs(line):
                if n > limit:
                    x, y = (s, i) if along_x else (i, s)
                    out.append({"side": side, "x": x, "y": y, "len": n})
    return out


def _chains(m: np.ndarray, limit: int) -> list[dict]:
    """Chains of equal-length overlapping runs in consecutive rows of `m`, longer than `limit` rows."""
    out, live = [], []                       # live: [start, length, first row, rows, first start] of open chains
    for y in range(m.shape[0] + 1):
        runs = _runs(m[y]) if y < m.shape[0] else []
        nxt = []
        for s, n in runs:
            prev = next((c for c in live if c[1] == n and c[0] < s + n and s < c[0] + c[1]), None)
            nxt.append([s, n, prev[2], prev[3] + 1, prev[4]] if prev else [s, n, y, 1, s])
        for c in live:
            if c[3] > limit and not any(d[2] == c[2] and d[3] == c[3] + 1 and d[1] == c[1] for d in nxt):
                out.append({"x": c[4], "y": c[2], "width": c[1], "len": c[3]})
        live = nxt
    return out


def uniform_widths(m: np.ndarray, limit: int = WIDTH_MAX, zone: np.ndarray | None = None) -> list[dict]:
    """Every stretch of one range width over `limit` cells starting inside `zone`: {axis, x, y (its first run's first
    cell), width, len}; axis `ns` for a north-south range (horizontal runs chained down the rows), `ew` for an
    east-west one."""
    ns = [{"axis": "ns", **c} for c in _chains(m, limit)]
    ew = [{"axis": "ew", "x": c["y"], "y": c["x"], "width": c["width"], "len": c["len"]} for c in _chains(m.T, limit)]
    return [w for w in ns + ew if zone is None or zone[w["y"], w["x"]]]


def route_cells(meta: dict) -> np.ndarray:
    """The pinned canoe routes' cells (a gorge bank's edge facing its river is not a range edge)."""
    m = np.zeros(meta["keep"].shape, bool)
    for cells in meta["routes"].values():
        for x, y in cells:
            m[y, x] = True
    return m


def ranges(g: np.ndarray, zone: np.ndarray | None = None, water: np.ndarray | None = None) -> dict:
    """The `ranges` line: OK when no straight mountain edge of a range is over 8 cells and no range is of one width
    over 10 (inside `zone`); the same measures outside it are reported."""
    m = g == "m"
    edges, widths = straight_edges(m, water=water, zone=zone), uniform_widths(m, zone=zone)
    why = []
    if edges:
        why.append(f"ranges: {len(edges)} straight mountain edges over {EDGE_MAX} cells, first "
                   + ", ".join(f"{e['side']} ({e['x']}, {e['y']}) x{e['len']}" for e in edges[:6]))
    if widths:
        why.append(f"ranges: {len(widths)} ranges of one width over {WIDTH_MAX} cells, first "
                   + ", ".join(f"{w['axis']} ({w['x']}, {w['y']}) w{w['width']} x{w['len']}" for w in widths[:6]))
    outside = 0
    if zone is not None:
        outside = len(straight_edges(m, water=water, zone=~zone)) + len(uniform_widths(m, zone=~zone))
    n = int((m & (True if zone is None else zone)).sum())
    return {"ok": not why, "why": why, "edges": edges, "widths": widths, "outside": outside,
            "note": f"{n} range mountain cells: no straight edge over {EDGE_MAX}, no width run over {WIDTH_MAX}; "
                    f"outside the ranges {outside} reported"}
