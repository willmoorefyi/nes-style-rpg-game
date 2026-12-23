"""Pass HW: each weapon's `family` from assets/data/items.yaml (the art tools' read of the game's own tag).
Pass RA (docs/REMIX_ATTACK_PLAN.md E1): and the preview-only weapons of assets/data/preview-weapons.yaml, so the
weapon atlas carries their overlay sprites."""
from __future__ import annotations

from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parents[2] / "assets" / "data"
ITEMS = DATA / "items.yaml"
PREVIEW = DATA / "preview-weapons.yaml"


REMIX = ITEMS.parent / "remix" / "items.yaml"   # pass RG: draft Remix gear, read by the art tools only


def _rows(path: Path) -> list:
    d = yaml.safe_load(path.read_text())
    return d if isinstance(d, list) else d.get("items", d)


def families(path: Path = ITEMS, preview: Path | None = PREVIEW) -> dict[str, str]:
    """{weapon id: family} of `path`; the default also reads the Remix gear records (pass RG) and the preview-only
    weapons (pass RA); a classic id wins over both."""
    out: dict[str, str] = {}
    extra = [REMIX] if path == ITEMS and REMIX.exists() else []
    extra += [preview] if preview is not None and preview.exists() else []
    for p in extra + [path]:
        # pass RW: a Remix off-hand piece with a `family` (an instrument, a tome, a fan, a tool) is drawn as a weapon too
        out.update({i["id"]: i["family"] for i in _rows(p)
                    if i.get("family") and (i.get("type") == "weapon" or (p == REMIX and i.get("slot") == "shield"))})
    return out
