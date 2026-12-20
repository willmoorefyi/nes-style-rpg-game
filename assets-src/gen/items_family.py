"""Pass HW: each weapon's `family` from assets/data/items.yaml (the art tools' read of the game's own tag).
Pass RA (docs/REMIX_ATTACK_PLAN.md E1): and the preview-only weapons of assets/data/preview-weapons.yaml, so the
weapon atlas carries their overlay sprites."""
from __future__ import annotations

from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parents[2] / "assets" / "data"
ITEMS = DATA / "items.yaml"
PREVIEW = DATA / "preview-weapons.yaml"


def _rows(path: Path) -> list:
    d = yaml.safe_load(path.read_text())
    return d if isinstance(d, list) else d.get("items", d)


def families(path: Path = ITEMS, preview: Path | None = PREVIEW) -> dict[str, str]:
    rows = _rows(path) + (_rows(preview) if preview is not None and preview.exists() else [])
    return {i["id"]: i["family"] for i in rows if i.get("type") == "weapon" and i.get("family")}
