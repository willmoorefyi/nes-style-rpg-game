"""PT3 R2 (docs/PLAYTEST_PT3_PLAN.md item 2): the gated `fords` line on the composed ground.

Every bridge `=` cell has water (Water `o`, river `r` or lake `≈`) on both flanks of its crossing: north and south of
it for an east-west crossing, east and west for a north-south one. A flank looks past the bridge's own `=` cells, so a
two-cell-wide bridge (the north bridge) is judged by the cells beyond it. Exempt: `meta["ford_exempt"]`, the cells
`world.py` lists from the act-1 pins (the bridge patch, the jetty, the footbridges, Pravoka's quay) and the harbour
piers of `meta["piers"]` (R4). The stray ford of the playtest, a bridge over a river's dry tail at (164, 133), is what
it refuses; `hydro.crossing` no longer makes one (a crossing without a wet-flanked run is filled as land).
"""
from __future__ import annotations

import numpy as np

WATER = ("o", "r", "≈")


def _flank(g: np.ndarray, x: int, y: int, dx: int, dy: int) -> str:
    """The first cell past the `=` run from (x, y) in direction (dx, dy); off the map is Water."""
    h, w = g.shape
    x, y = x + dx, y + dy
    while 0 <= x < w and 0 <= y < h and g[y, x] == "=":
        x, y = x + dx, y + dy
    return str(g[y, x]) if 0 <= x < w and 0 <= y < h else "o"


def dry_fords(g: np.ndarray, exempt) -> list[tuple[int, int]]:
    """The `=` cells outside `exempt` with water on neither pair of opposite flanks, row-major."""
    out = []
    for y, x in np.argwhere(g == "="):
        x, y = int(x), int(y)
        if (x, y) in exempt:
            continue
        ns = _flank(g, x, y, 0, -1) in WATER and _flank(g, x, y, 0, 1) in WATER
        ew = _flank(g, x, y, -1, 0) in WATER and _flank(g, x, y, 1, 0) in WATER
        if not (ns or ew):
            out.append((x, y))
    return out


def fords(g: np.ndarray, meta: dict) -> dict:
    """The `fords` line: OK when no bridge cell outside the exempt ones is dry on a flank of its crossing."""
    exempt = {tuple(c) for c in meta.get("ford_exempt") or ()}
    bad = dry_fords(g, exempt)
    n = int((g == "=").sum())
    why = [f"fords: {len(bad)} bridge cells without water on both flanks of their crossing, first "
           + ", ".join(f"({x}, {y})" for x, y in bad[:6])] if bad else []
    return {"ok": not bad, "why": why, "bad": bad,
            "note": f"{n} bridge cells, {sum(1 for x, y in exempt if g[y, x] == '=')} exempt; all wet-flanked"}
