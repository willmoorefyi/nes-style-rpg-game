"""Pass S1's `orig_legs` check (docs/STEPS_ORIG_PLAN.md 3.3): each leg of `assets/data/orig-travel.yaml` walked on the
world source's ground (every patch on), the twin of the verifier's `travelMeasure.legSteps` on the compiled map.

A leg starts on the origin entrance's arrival cell and ends on the door cell beside the target's arrival, in the
leg's modes: walking (`walk`), the canoe on River / Lake (`r`, `≈`) and the ship on Water (`o`). The ship is parked
on the leg's dock (`ship:`), boarded by stepping onto it, and leaves the party from any dock onto an adjacent
walkable cell (fieldRulesVehicles.stepMode). Door cells other than the goal end a walk (they are transitions). The
BFS is planar, like the other source gates; the seam is open ocean (D-WR-2), so no leg crosses it.

The line fails only on an `enforce: true` leg out of its window; a leg with a ruled exception is reported, never
failed.
"""
from __future__ import annotations

from collections import deque
from pathlib import Path

import yaml

from .gates import walk, with_patches
from .gates_canoe import D4

TARGETS = Path(__file__).resolve().parents[3] / "assets" / "data" / "orig-travel.yaml"


def window(orig: int, tol: dict) -> tuple[int, int]:
    """The original's step window (the TS `stepWindow`): the ratio window, or +-shortSteps under shortBelow."""
    if orig < tol["shortBelow"]:
        return max(0, orig - tol["shortSteps"]), orig + tol["shortSteps"]
    return round(orig * tol["ratio"][0]), round(orig * tol["ratio"][1])


def leg_path(h, start, goal, modes, docks, ship_at, doors) -> list | None:
    """The fewest-steps path from `start` to `goal` over (x, y, mode), [start, ..., goal] (first found in D4 order), or
    None."""
    H, W = h.shape
    on_foot = walk(h)
    canoe_ok = (h == "r") | (h == "≈")
    water = h == "o"
    s = (start[0], start[1], "walking")
    par = {s: None}
    q = deque([s])
    while q:
        c = q.popleft()
        x, y, m = c
        for dx, dy in D4:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H):
                continue
            if (nx, ny) == goal and m == "walking":
                out = [(nx, ny, "walking")]
                while c is not None:
                    out.append(c)
                    c = par[c]
                return out[::-1]
            if (nx, ny) in doors:
                continue
            cand = []
            if m in ("walking", "canoe"):
                if m == "walking" and "ship" in modes and (nx, ny) == ship_at:
                    cand.append("ship")
                elif on_foot[ny, nx]:
                    cand.append("walking")
                elif "canoe" in modes and canoe_ok[ny, nx]:
                    cand.append("canoe")
            elif m == "ship":
                if water[ny, nx]:
                    cand.append("ship")
                elif (x, y) in docks and on_foot[ny, nx]:
                    cand.append("walking")
            for nm in cand:
                n = (nx, ny, nm)
                if n not in par:
                    par[n] = c
                    q.append(n)
    return None


def leg_steps(h, start, goal, modes, docks, ship_at, doors) -> int | None:
    """Fewest steps from `start` to `goal` over (x, y, mode), or None."""
    p = leg_path(h, start, goal, modes, docks, ship_at, doors)
    return len(p) - 1 if p else None


def orig_legs(g, meta, transitions, targets: dict | None = None) -> dict:
    t = targets or yaml.safe_load(TARGETS.read_text())
    tol, ents = t["tolerance"], meta["entrances"]
    exempt = {e["leg"] for e in t.get("exceptions") or []}
    docks = {d["id"]: (d["x"], d["y"]) for d in meta["docks"]}
    doors = {(tr["x"], tr["y"]) for tr in transitions}
    h = with_patches(g, meta)
    legs, why, inside = {}, [], 0
    for leg in t["legs"]:
        a, b = ents.get(leg["from"]), ents.get(leg["to"])
        goal = next((d for d in doors if b and abs(d[0] - b[0]) + abs(d[1] - b[1]) == 1), None)
        n = leg_steps(h, tuple(a), goal, set(leg["modes"]), set(docks.values()), docks.get(leg.get("ship")),
                      doors) if a and goal else None
        lo, hi = window(leg["orig"], tol)
        ok = n is not None and lo <= n <= hi
        inside += ok
        legs[leg["id"]] = {"steps": n, "window": [lo, hi], "orig": leg["orig"], "ok": ok, "exempt": leg["id"] in exempt}
        if leg.get("enforce") and leg["id"] not in exempt and not ok:
            why.append(f"leg {leg['id']}: {n} steps, window {lo}-{hi} (the original {leg['orig']})")
    note = (f"{len(legs)} legs, {inside} in window, {sum(1 for x in t['legs'] if x.get('enforce'))} enforced, "
            f"{len(exempt)} exempt")
    return {"ok": not why, "why": why, "note": note, "legs": legs}
