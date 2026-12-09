"""CS-4 (docs/CLASSIC_SITES_PLAN.md CS-L64): the `sites` line's canoe reach. FIRE's sites lie inside its canoe rivers
and the Rime Hollow, so a band whose first stage owns the canoe reaches its doors on foot and by canoe."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from worldgen import gates


def canoe_bands(data: dict, quest_file: Path, quest: dict | None = None) -> set[str]:
    """The bands whose first stage has the canoe among its ancestors' (or its own) item grants."""
    quest = quest or yaml.safe_load(quest_file.read_text())
    st = {s["id"]: s for s in quest["stages"]}
    out = set()
    for b, rec in (data.get("bands") or {}).items():
        seen, todo = set(), [rec["stages"][0]]
        while todo:
            i = todo.pop()
            if i not in seen:
                seen.add(i)
                todo += list(st[i].get("after") or ())
        if any("canoe" in (st[a]["grants"].get("items") or ()) for a in seen):
            out.add(b)
    return out


def canoe_cut(cut: np.ndarray, cover) -> np.ndarray:
    """The walk + canoe cells of the canal-cut ground, the sites' door and object cells left out."""
    out = gates.canoe(cut)
    for x, y in cover:
        out[y, x] = False
    return out
