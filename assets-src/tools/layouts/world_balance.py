"""The world map's encounter chances (pass S1, docs/STEPS_ORIG_PLAN.md D-S2, D-S6): the original's per-step chance.

Pass S1 retired NW-5's step-mean scaling (`STEP_FACTOR` and its `CAP`, fitted 0.67-2.25 per zone so each stage's walk
earned pass W's xp): the world now rolls the original's chances, out of 256 per counted step: 10 on foot and by canoe (every
walking and canoe zone, and the map default), 6 by ship (every `modes: [ship]` zone; the original's 3 until PT3 R5, user
ruling 2026-11-30: at 3 the Pravoka -> Elfheim voyage was calm about 1 time in 5), none in the airship. The balance
levers are each stage's `grind` and the geometry (5.5). `apply` writes `encounterChance` on the map and on
every zone and drops the legacy `encounterRate` (D-S1).
"""
from __future__ import annotations

WORLD_CHANCE = 10                             # The original's world chance on foot and by canoe (x / 256)
SHIP_CHANCE = 6                               # ... by ship (PT3 R5, user ruling 2026-11-30: the original's 3 doubled)


def chance(zone: dict) -> int:
    """A zone's chance: SHIP_CHANCE (6) for a ship-only zone, else the original's 10."""
    return SHIP_CHANCE if list(zone.get("modes") or []) == ["ship"] else WORLD_CHANCE


def apply(doc: dict) -> None:
    """Give the world source and every zone the original's `encounterChance` (in place); no `encounterRate` is left."""
    doc.pop("encounterRate", None)
    doc["encounterChance"] = WORLD_CHANCE
    for z in doc.get("encounterZones") or []:
        z.pop("encounterRate", None)
        z["encounterChance"] = chance(z)
