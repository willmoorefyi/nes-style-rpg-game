"""PT3 Rev 2.1 "R4 berth invariant" (docs/PLAYTEST_PT3_PLAN.md): the gated `berths` line on the composed ground.

The field lets the ship land from any berth of a dock (`fieldRules.dockFor`), while the verifier models only the
canonical berth, the dock's (x, y). The two agree when, with the patches off and on:
- each berth is in the same ship component (4-connected Water) as its dock's canonical berth;
- every walkable 4-neighbour of each berth is in the same walking component as the canonical berth's land side (its
  walkable 4-neighbours), and is no gate, transition or patch cell.
Its TypeScript twin is `tests/systems/fieldRulesBerths.test.ts`; its failing fixture is in `selftest_pt3.py`.
"""
from __future__ import annotations

import numpy as np

from .gates import walk, with_patches
from .geom import components

N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _check(h: np.ndarray, docks: list[dict], banned: set, label: str) -> list[str]:
    ship, _ = components(h == "o")
    w = walk(h)
    land, _ = components(w)
    n, m = h.shape
    why = []
    for d in docks:
        cx, cy = d["x"], d["y"]
        side = {int(land[cy + b, cx + a]) for a, b in N4 if 0 <= cy + b < n and 0 <= cx + a < m and w[cy + b, cx + a]}
        if len(side) != 1:
            why.append(f"berths ({label}): dock {d['id']}'s canonical berth ({cx}, {cy}) has {len(side)} land sides")
            continue
        for x, y in [(cx, cy)] + [tuple(b) for b in d.get("berths") or ()]:
            if h[y, x] != "o" or ship[y, x] != ship[cy, cx]:
                why.append(f"berths ({label}): dock {d['id']}'s berth ({x}, {y}) is not in its ship component")
                continue
            for a, b in N4:
                q = (x + a, y + b)
                if not w[q[1], q[0]]:
                    continue
                if int(land[q[1], q[0]]) not in side:
                    why.append(f"berths ({label}): dock {d['id']}'s berth ({x}, {y}) faces {q}, another walking "
                               "component")
                elif q in banned:
                    why.append(f"berths ({label}): dock {d['id']}'s berth ({x}, {y}) faces {q}, a gate, transition "
                               "or patch cell")
    return why


def patch_cells(meta: dict, patches: list | None = None) -> set:
    """Every patch cell: of the source's patch records `patches` (`doc["patches"]`, as the TS twin reads them), else
    of every patch the composer's meta carries (the bridge and the canal)."""
    if patches is None:
        patches = [{"cells": meta["bridge"]}, {"cells": meta["canal"]}]
    return {tuple(int(v) for v in c) for p in patches for c in p["cells"]}


def berths(g: np.ndarray, meta: dict, transitions: list, gates: list, patches: list | None = None) -> dict:
    """The `berths` line, over meta["docks"] (x, y and `berths`); `patches`: the source's patch records."""
    banned = {(t["x"], t["y"]) for t in transitions} | {(k["x"], k["y"]) for k in gates}
    banned |= patch_cells(meta, patches)
    why = []
    for label, on in (("patches off", False), ("patches on", True)):
        why += _check(with_patches(g, meta, on, on), meta["docks"], banned, label)
    per = ", ".join(f"{d['id']} {1 + len(d.get('berths') or ())}" for d in meta["docks"])
    return {"ok": not why, "why": sorted(set(why)), "note": f"berths per dock: {per}"}
