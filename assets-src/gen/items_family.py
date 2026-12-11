"""Pass HW: each weapon's `family` from assets/data/items.yaml (the art tools' read of the game's own tag)."""
from __future__ import annotations

from pathlib import Path

import yaml

ITEMS = Path(__file__).resolve().parents[2] / "assets" / "data" / "items.yaml"


def families(path: Path = ITEMS) -> dict[str, str]:
    d = yaml.safe_load(path.read_text())
    items = d if isinstance(d, list) else d.get("items", d)
    return {i["id"]: i["family"] for i in items if i.get("type") == "weapon" and i.get("family")}
