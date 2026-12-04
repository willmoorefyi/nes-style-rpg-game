"""Pass TD (docs/TOWN_DRESS_PLAN.md): place the new town props of Onrac and Gaia.

The props are the cells td_<id>_<r>_<c> of assets-src/gen/approved/town/props_td (gen/town_dress_cut.py), static
`collide: alpha` decos: a prop blocks only the cells its art covers, from 5 % of a cell (`alpha_min` 0.05: the poles,
posts and flag lines cover 10-20 % of their cells and would be walked through at the default 25 %). Their sizes are
read from the sheet's json, so a re-cut that changes a prop's cells moves its parts with it. Props two cells tall stand behind their top row (the
walk-behind rule: their families are listed in tools/walk_behind.py FAMILY_ROWS).

    import town_dress as TD
    TD.place(doc, [("onr_anchor", 20, 4), ...])      # after town_theme.apply, before write_map
"""
from __future__ import annotations

import json
from pathlib import Path

SHEET = Path(__file__).resolve().parents[2] / "gen" / "approved" / "town" / "props_td.json"
ALPHA_MIN = 0.05
_SIZES: dict[str, tuple[int, int]] | None = None


def sizes() -> dict[str, tuple[int, int]]:
    """{prop id: (cells w, h)} of the approved sheet."""
    global _SIZES
    if _SIZES is None:
        props = json.loads(SHEET.read_text())["props"]
        _SIZES = {pid: (p["cells"][0], p["cells"][1]) for pid, p in props.items()}
    return _SIZES


def parts(pid: str) -> list[list[str]]:
    w, h = sizes()[pid]
    return [[f"td_{pid}_{r}_{c}" for c in range(w)] for r in range(h)]


def place(doc: dict, rows: list[tuple[str, int, int]]) -> dict:
    """Append one deco per (prop id, x, y) row, (x, y) the prop's top-left cell."""
    for pid, x, y in rows:
        doc["objects"].append({"type": "deco", "parts": parts(pid), "x": x, "y": y, "collide": "alpha",
                               "alpha_min": ALPHA_MIN})
    return doc
