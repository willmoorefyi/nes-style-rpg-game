"""Pass HW: each weapon's `family` from assets/data/items.yaml (the art tools' read of the game's own tag)."""
from __future__ import annotations

from pathlib import Path

import yaml

ITEMS = Path(__file__).resolve().parents[2] / "assets" / "data" / "items.yaml"


REMIX = ITEMS.parent / "remix" / "items.yaml"   # pass RG: draft Remix gear, read by the art tools only


def families(path: Path = ITEMS) -> dict[str, str]:
    """{weapon id: family} of `path`; the default also reads the Remix gear records (classic ids win)."""
    out: dict[str, str] = {}
    for p in ([REMIX, path] if path == ITEMS and REMIX.exists() else [path]):
        d = yaml.safe_load(p.read_text())
        items = d if isinstance(d, list) else d.get("items", d)
        out.update({i["id"]: i["family"] for i in items if i.get("type") == "weapon" and i.get("family")})
    return out
