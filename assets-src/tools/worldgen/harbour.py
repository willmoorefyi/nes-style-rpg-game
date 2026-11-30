"""Stage `harbours` (docs/PLAYTEST_PT3_PLAN.md item 7, Rev 2 R4, Rev 2.1 "R4 berth invariant"): a harbour per dock,
stamped right after `stamps.docks`.

A `Harbour` record (the table is `layouts/world_harbours.py`) is drawn relative to its dock's stamped cell D:
- the bay: a rectangle of Water (3-5 wide, 4-6 deep) carved into the land toward the town, open on its `mouth` side
  (the row of cells just outside it there becomes Water too: the short mouth);
- the quay, cobble `:`: the row outside the bay's head (the side facing the mouth), corners included, and the two
  side-wall cells nearest the head on each side named in `side_quay`; a side-wall cell that is Water or lake becomes
  quay too, so the bay is closed on its three sides; rock (`m`) is never paved (it closes the bay as it is);
- the pier, planks `=`: 1 wide, 2-3 cells from the head quay into the bay (listed in `meta["piers"]`, which the
  `fords` line exempts);
- the berths (Rev 2.1): the bay's Water cells 4-adjacent to the quay or the pier, and the canonical berth `berth`,
  which becomes the dock's (x, y); the others are the dock's `berths`.
An act-1 harbour (`hand`, Pravoka's inside KEEP_RECTS) is drawn by hand in act 1's template: the stamp carves nothing
there (the bay and the pier are the template's) and only paves its quay (the composer keeps no template road char).

Never touched: a kept cell (act 1's template, KEEP_RECTS), a site or its door, a pinned route, the canal; and in the
`rock` mask (the wall lines and barrier ridges, the massif cells, the gorge banks) no bay is carved and no Water is
paved, so a harbour never changes what crosses a range, a wall or a gorge (a dry land cell there may still be paved:
it stays walkable). A record that would do either raises ValueError (the table is fixed, the world deterministic).
The one exception is the act-1 `hand` harbour (Pravoka's, inside KEEP_RECTS): its quay is paved over the kept
template cells unguarded (`stamp`), as the template's bay and pier are its own. The quay cells beside the bay
are the harbour's exemptions (`exempt`, at most EXEMPT_MAX per dock); every harbour cell is frozen against the jogs.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

Cell = tuple[int, int]
SIDES = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}
EXEMPT_MAX = 20                              # R4: quay edges on the exemption list, per dock
QUAY_SIDE = 2                                # side-wall cells nearest the head that are paved


@dataclass(frozen=True)
class Harbour:
    """A dock's harbour, every cell relative to the dock's stamped cell D (world cells: D + rel)."""
    dock: str
    bay: tuple[int, int, int, int]           # x0, y0, x1, y1 (inclusive)
    mouth: str                               # N, S, E or W: the bay's open side
    pier: tuple[Cell, ...]                   # from the head quay into the bay
    berth: Cell                              # the canonical berth (the dock's new x, y)
    side_quay: tuple[str, ...] = ()          # the side walls paved near the head (default: both)
    hand: bool = False                       # drawn in act 1's template, not stamped


def geometry(h: Harbour, d: Cell) -> dict:
    """The record's cells in world cells: bay, mouth, head (with its corners), side walls by side, pier, berth."""
    (dx0, dy0, dx1, dy1), (x, y) = h.bay, d
    x0, y0, x1, y1 = x + dx0, y + dy0, x + dx1, y + dy1
    bay = [(cx, cy) for cy in range(y0, y1 + 1) for cx in range(x0, x1 + 1)]
    out = {"N": [(cx, y0 - 1) for cx in range(x0 - 1, x1 + 2)], "S": [(cx, y1 + 1) for cx in range(x0 - 1, x1 + 2)],
           "W": [(x0 - 1, cy) for cy in range(y0, y1 + 1)], "E": [(x1 + 1, cy) for cy in range(y0, y1 + 1)]}
    head = {"N": "S", "S": "N", "E": "W", "W": "E"}[h.mouth]
    mouth = [c for c in out[h.mouth] if x0 <= c[0] <= x1] if h.mouth in "NS" else list(out[h.mouth])
    if h.mouth in "EW":                      # the head column's corners are the N / S rows' end cells
        hx = x0 - 1 if head == "W" else x1 + 1
        heads = [(hx, y0 - 1)] + out[head] + [(hx, y1 + 1)]
        sides = {"N": out["N"][1:-1], "S": out["S"][1:-1]}
    else:
        heads = out[head]
        sides = {"W": out["W"], "E": out["E"]}
    hv = SIDES[head]
    near = {s: sorted(cs, key=lambda c: -(c[0] * hv[0] + c[1] * hv[1]))[:QUAY_SIDE] for s, cs in sides.items()}
    return {"rect": (x0, y0, x1, y1), "bay": bay, "mouth": mouth, "head": heads, "sides": sides, "near": near,
            "pier": [(x + px, y + py) for px, py in h.pier], "berth": (x + h.berth[0], y + h.berth[1])}


def _guard(h: Harbour, c: Cell, banned: np.ndarray, why: str) -> None:
    if banned[c[1], c[0]]:
        raise ValueError(f"harbour {h.dock}: {why} cell {c} is kept (template, site, door, route or canal; or a "
                         "wall, massif or gorge bank cell)")


def stamp(g: np.ndarray, h: Harbour, d: Cell, banned: np.ndarray, rock: np.ndarray | None = None) -> dict:
    """Draw one harbour on `g` in place (an act-1 one: its quay only); returns its record. `rock`: the cells where
    no bay is carved and no Water paved (see the module doc; None: none)."""
    geo = geometry(h, d)
    pier = set(geo["pier"])
    hard = banned if rock is None else banned | rock
    if not h.hand:
        for c in geo["bay"] + geo["mouth"]:
            _guard(h, c, hard, "bay")
            g[c[1], c[0]] = "=" if c in pier else "o"
    # the quay (an act-1 harbour's too: its template keeps no road char `:`, so it is paved here, unguarded)
    paved = set(geo["head"])
    for s in h.side_quay or tuple(geo["near"]):
        paved |= set(geo["near"][s])
    for s, cs in geo["sides"].items():
        paved |= {c for c in cs if g[c[1], c[0]] in "o≈"}
    for c in sorted(paved, key=lambda q: (q[1], q[0])):
        if g[c[1], c[0]] == "m":
            continue
        if not h.hand:
            _guard(h, c, hard if g[c[1], c[0]] in "o≈r" else banned, "quay")   # Water paved: as a bay
        g[c[1], c[0]] = ":"
    rim = geo["head"] + [c for cs in geo["sides"].values() for c in cs]
    quay = sorted({c for c in rim if g[c[1], c[0]] == ":"}, key=lambda q: (q[1], q[0]))
    walk = set(quay) | pier
    water = [c for c in geo["bay"] if g[c[1], c[0]] == "o"]
    berths = [c for c in water if any((c[0] + a, c[1] + b) in walk for a, b in SIDES.values())]
    if geo["berth"] not in water:
        raise ValueError(f"harbour {h.dock}: the canonical berth {geo['berth']} is not bay Water")
    berths = sorted(set(berths) | {geo["berth"]}, key=lambda q: (q[1], q[0]))
    exempt = [c for c in quay if any((c[0] + a, c[1] + b) in set(water) for a, b in SIDES.values())]
    if len(exempt) > EXEMPT_MAX:
        raise ValueError(f"harbour {h.dock}: {len(exempt)} quay edge cells over {EXEMPT_MAX}")
    return {"dock": h.dock, "hand": h.hand, "rect": list(geo["rect"]), "mouth": h.mouth, "bay": water, "quay": quay,
            "pier": sorted(pier, key=lambda q: (q[1], q[0])), "berth": geo["berth"], "berths": berths,
            "exempt": exempt, "cells": geo["bay"] + geo["mouth"] + rim, "lane": _lane_end(geo["mouth"], h.mouth)}


def _lane_end(mouth: list[Cell], side: str) -> dict:
    """The cell just off the middle of the bay's mouth: where `gates.straits` measures a harbour's ship lane from
    (the bay, 3 wide with its pier, is narrower than a lane by design; this is where the dock's cove met the sea)."""
    (x, y), (dx, dy) = mouth[len(mouth) // 2], SIDES[side]
    return {"x": int(x + dx), "y": int(y + dy)}


def harbours(g: np.ndarray, docks: list[dict], table: tuple[Harbour, ...], banned: np.ndarray,
             rock: np.ndarray | None = None) -> list[dict]:
    """Stamp every record of `table` whose dock is in `docks` (meta["docks"], edited in place: x, y become the
    canonical berth, `berths` the others); returns the records in table order. `rock`: see `stamp`."""
    by_id = {d["id"]: d for d in docks}
    out = []
    for h in table:
        d = by_id.get(h.dock)
        if d is None:
            continue
        r = stamp(g, h, (d["x"], d["y"]), banned, rock)
        d["x"], d["y"] = (int(v) for v in r["berth"])
        d["berths"] = [[int(x), int(y)] for x, y in r["berths"] if (x, y) != r["berth"]]
        out.append(r)
    return out


def mask(records: list[dict], shape: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    """(every harbour cell, frozen against the jogs; the exempt quay edges)."""
    cells, ex = np.zeros(shape, bool), np.zeros(shape, bool)
    for r in records:
        for x, y in r["cells"]:
            cells[y, x] = True
        for x, y in r["exempt"]:
            ex[y, x] = True
    return cells, ex
