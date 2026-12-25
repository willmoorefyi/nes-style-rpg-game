"""Pass S1's `approaches` check (docs/STEPS_ORIG_PLAN.md 5.3.5, D-S13): each `Approach` record of the merged spec,
walked on the world source's ground (every patch on) as `orig_legs` walks its leg (`gates_orig.leg_path`):

1. the shortest path in the leg's modes is within the leg's window (`assets/data/orig-travel.yaml`);
2. report only: its steps over the Manhattan distance between the two arrivals, beside the original's `orig_detour`;
3. its last 8 steps come from `side` (the larger of the x and y displacement; `N` = moving south into the site);
4. the barrier is load-bearing: with the cells of the named features (`barrier`) that block the leg's modes made
   grass, the shortest path is at most Manhattan + 0.5 x (steps - Manhattan). Skipped for a leg with the ship (its
   water is not a barrier we shape) and for a leg whose window's upper end is within 10 % of its Manhattan distance
   (no detour to force; report only).

A barrier name is a named `Barrier`, `WallLine` (id), `Ridge`, `Lake`, or a canoe route of the spec; its cells are the
leg-blocking cells within its reach of the line (a barrier's base + noise + 1.5, a wall 3, a ridge 1.5 x its width, a
lake's radius + 1.5, a route 2.5). The record must agree with its leg (start, site, modes, the original's steps).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from . import spec as S
from .gates import walk, with_patches
from .gates_orig import TARGETS, leg_path, window
from .geom import disc, pline

SIDE_STEPS = 8


def side(path) -> str | None:
    """The compass side the path's last 8 steps come from (phase 1's `approach.py`; planar)."""
    if not path or len(path) < SIDE_STEPS + 1:
        return None
    (x0, y0, _), (x1, y1, _) = path[-(SIDE_STEPS + 1)], path[-1]
    dx, dy = x1 - x0, y1 - y0
    if abs(dx) >= abs(dy):
        return "W" if dx > 0 else "E"
    return "N" if dy > 0 else "S"


def feature_mask(b, name: str, shape, named: dict | None = None) -> np.ndarray | None:
    """The cells within reach of the named feature of the merged spec `b` (None: no such feature); act 1's kept walls
    and ranges (`named`: the composer's `meta["named"]`, else `Template.named`) are their own cells and their
    4-neighbours."""
    if named is None:
        named = b.template.named if b.template is not None else {}
    if name in named:
        m = np.zeros(shape, bool)
        for x, y in named[name]:
            m[y, x] = True
        return m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    for br in b.barriers:
        if br.name == name:
            return pline(S.poly(br.points)) < br.base + br.rn + 1.5
    for wl in b.walls:
        if wl.id == name:
            return pline(S.poly(wl.points)) < 3.0
    for r in b.ridges:
        if r.name == name:
            return pline(S.poly(r.points)) < 1.5 * r.width
    for lk in b.lakes:
        if lk.name == name:
            return disc(*S.poly([lk.centre])[0], lk.radius + 1.5)
    if name in b.routes:
        return pline(S.poly(b.routes[name])) < 2.5
    return None


def _blocking(h: np.ndarray, modes) -> np.ndarray:
    """Cells the leg's modes cannot enter (without the ship: water too)."""
    ok = walk(h)
    if "canoe" in modes:
        ok |= np.isin(h, ["r", "≈"])
    if "ship" in modes:
        ok |= h == "o"
    return ~ok


def approaches(g, meta, b, transitions, targets: dict | None = None) -> dict:
    t = targets or yaml.safe_load(Path(TARGETS).read_text())
    tol, ents = t["tolerance"], meta["entrances"]
    legs = {x["id"]: x for x in t["legs"]}
    docks = {d["id"]: (d["x"], d["y"]) for d in meta["docks"]}
    doors = {(tr["x"], tr["y"]) for tr in transitions}
    h = with_patches(g, meta)
    rows, why = {}, []
    for ap in b.approaches:
        leg = legs.get(ap.leg)
        if leg is None or (leg["from"], leg["to"], sorted(leg["modes"]), leg["orig"]) != \
                (ap.start, ap.site, sorted(ap.modes), ap.orig_steps):
            why.append(f"approach {ap.leg}: does not match its orig-travel.yaml leg")
            continue
        a, s = ents.get(ap.start), ents.get(ap.site)
        goal = next((d for d in doors if s and abs(d[0] - s[0]) + abs(d[1] - s[1]) == 1), None)
        args = (set(ap.modes), set(docks.values()), docks.get(leg.get("ship")), doors)
        path = leg_path(h, tuple(a), goal, *args) if a and goal else None
        n = len(path) - 1 if path else None
        lo, hi = window(ap.orig_steps, tol)
        man = abs(s[0] - a[0]) + abs(s[1] - a[1]) if a and s else 0
        got = side(path)
        row = {"steps": n, "window": [lo, hi], "manhattan": man, "detour": round(n / man, 2) if n and man else None,
               "orig_detour": ap.orig_detour, "side": got, "want_side": ap.side}
        if n is None or not lo <= n <= hi:
            why.append(f"approach {ap.leg}: {n} steps, window {lo}-{hi} (the original {ap.orig_steps})")
        if got != ap.side:
            why.append(f"approach {ap.leg}: enters from {got}, not {ap.side}")
        if "ship" in ap.modes or not ap.barrier or hi <= 1.1 * man:
            row["barrier"] = "report only"
        elif n is not None:
            m = np.zeros(g.shape, bool)
            for nm in ap.barrier:
                fm = feature_mask(b, nm, g.shape, meta.get("named"))
                if fm is None:
                    why.append(f"approach {ap.leg}: no feature named {nm!r}")
                    continue
                m |= fm
            hh = h.copy()
            hh[m & _blocking(h, ap.modes)] = "."
            p2 = leg_path(hh, tuple(a), goal, *args)
            n2 = len(p2) - 1 if p2 else None
            cap = man + 0.5 * (n - man)
            row["without_barrier"] = n2
            if n2 is None or n2 > cap:
                why.append(f"approach {ap.leg}: without {', '.join(ap.barrier)} the path is {n2} steps, over "
                           f"{cap:.0f} (the barrier does not force half the detour)")
        rows[ap.leg] = row
    note = ", ".join(f"{k} {v['steps']} {v['side']}" + (f" ({v['without_barrier']} without)"
                                                         if "without_barrier" in v else "") for k, v in rows.items())
    return {"ok": not why, "why": why, "note": f"{len(rows)} approaches: {note}", "rows": rows}
