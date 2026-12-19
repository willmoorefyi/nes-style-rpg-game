"""Pass HW, D-HW48 (docs/HERO_WEAPON_PLAN.md): the Python twin of src/data/classRows.ts.

The one resolver of a per-class row of weapon-motion.yaml (`weaponHands.classes`, `twoStick.tuck.classes`,
`idleHold.classes`, `midGrip.classes`, `carryGrip.classes`): a class's own row always wins; a class without one reads
the row of its `copyOf` class (assets/data/classes.yaml). One hop: only an original can be copied, so every new class
copies a classic class. `equip_class` is the class whose gear a class equips (items.yaml `usableBy`, through `copyOf`).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent.parent.parent / "assets" / "data"


@lru_cache(maxsize=1)
def copies() -> dict[str, str]:
    """{class id: the class it copies}, from classes.yaml."""
    return {c["id"]: c["copyOf"] for c in yaml.safe_load((DATA / "classes.yaml").read_text()) if c.get("copyOf")}


def copy_of(cls: str) -> str | None:
    return copies().get(cls)


def equip_class(cls: str) -> str:
    """The class whose weapons `cls` equips: its `copyOf` class, else itself (EquipmentRules.equipClassOf)."""
    return copy_of(cls) or cls


def class_row(rows: dict | None, cls: str, copy: dict[str, str] | None = None):
    """classRow: the row of `cls` in a per-class table: its own, else its `copyOf` class's, else None.
    `copy`: the copy map (default: classes.yaml)."""
    rows = rows or {}
    if cls in rows:
        return rows[cls]
    of = (copies() if copy is None else copy).get(cls)
    return rows.get(of) if of is not None else None


def selftest() -> int:
    copy = {"barbarian": "warrior"}
    rows = {"warrior": 1, "monk": 2}
    bad = [n for n, ok in (
        ("own row", class_row(rows, "monk", copy) == 2),
        ("copy's row", class_row(rows, "barbarian", copy) == 1),
        ("own row wins", class_row({**rows, "barbarian": 3}, "barbarian", copy) == 3),
        ("no row", class_row(rows, "thief", copy) is None and class_row(None, "barbarian", copy) is None),
        ("one hop", class_row({"warrior": 1}, "x", {"x": "barbarian", "barbarian": "warrior"}) is None),
        ("classes.yaml: every copy names an original", all(o not in copies() for o in copies().values())),
        ("classes.yaml: equip class", equip_class("barbarian") == "warrior" and equip_class("warrior") == "warrior"),
    ) if not ok]
    print("hero_hw_rows selftest:", "OK" if not bad else f"FAILED {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(selftest())
