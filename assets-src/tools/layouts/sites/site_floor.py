"""Pass CS (docs/CLASSIC_SITES_PLAN.md 6, G2): one floor of a Classic site, like `marsh_common.Floor`. It writes the
site's common fields: the NOTE (Concept, Distinct, Topology) in the header, `encounterChance` 8 with a five-row table
(0 on a quiet map), `canSave`, no `camp`, the `exit` (the EXIT spell's target, the site's door), the dungeon music and
the reachability roots of floors split by doors, drops or levers. Chests come from `site_loot.chest_npc`.

  python3 -I assets-src/tools/layouts/<region>/<script>.py && python3 -I assets-src/tools/build_map.py <map id>
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from common import Room  # noqa: E402

KITS = ["temple", "castle", "interior", "town"]
CHANCE = 8                                # FF1's dungeon chance, 8/256 per step (plan 6, Q7)
CRYPT = {"floor_stone": {"from": "ar_temple_floor_cool", "shade": 1.1},
         "rubble": {"from": "ar_temple_rubble_cool", "shade": 1.1},
         "in_wall_top": {"from": "temple_wall_top", "shade": 0.3},
         "in_wall_face": {"from": "temple_wall_face", "shade": 0.95},
         "floor": {"from": "cobble", "shade": 0.6}}
CAVE = {"floor_stone": {"from": "ar_cave"}, "rubble": {"from": "ar_temple_rubble_cool", "shade": 1.1},
        "in_wall_top": {"from": "temple_wall_top", "shade": 0.35},
        "in_wall_face": {"from": "temple_wall_face", "hue": -170, "sat": 1.3, "shade": 1.0},
        "floor": {"from": "ar_dirt", "shade": 0.8}, "water": {"from": "water", "shade": 0.7}}
LEGEND = "legend: W wall top  F wall face  - floor  _ path  % rubble  ≈ water"


class SiteFloor(Room):
    """A site map: an Interior grid of solid wall, rooms carved out by the script."""

    def __init__(self, n: int, map_id: str, name: str, w: int, h: int, *, script: str, mats: dict | None = None,
                 exit_to: tuple[str, str]):
        super().__init__(map_id, name, w, h)
        self.n, self.script, self.mats = n, script, mats or CRYPT
        self.exit = {"map": exit_to[0], "entrance": exit_to[1]}
        self.inspect: list[dict] = []
        self.patches: list[dict] = []
        self.sequences: list[dict] = []
        self.encounters_: list[dict] = []
        self.gates: list[dict] = []

    def look(self, x: int, y: int, *lines: str, **lever) -> None:
        """An inspect cell (two plain lines, the repo's style); `lever` adds M2's fields."""
        self.inspect.append({"x": x, "y": y, "text": list(lines), **lever})

    def patch(self, pid: str, flag: str, cells: list[tuple[int, int]], ground: str = "-", objects: list | None = None) -> None:
        """A terrain patch while `flag` is set (a crypt door, a false wall): its cells take `ground`."""
        rec = {"id": pid, "flag": flag, "ground": ground, "cells": [list(c) for c in cells]}
        if objects:
            rec["objects"] = objects
        self.patches.append(rec)

    def boss(self, x: int, y: int, enemies: list[str], message: str) -> None:
        self.encounters_.append({"x": x, "y": y, "enemyIds": enemies, "flag": f"CS{self.n:02d}_BOSS", "isBoss": True,
                                 "message": message})

    def write_floor(self, header: str, entrances: dict, *, table: list[dict] | None, roots: list | None = None,
                    backdrop: str = "temple", extra: dict | None = None, music: str = "dungeon"):
        """`table`: the floor's five rows (None: a quiet map, chance 0). `roots`: the entrances (names or cells) the
        compiler's reachability check also starts from (areas behind levers and drops; the solver proves them)."""
        quiet = {"encounterChance": CHANCE if table else 0, **({"encounters": table} if table else {}),
                 "battleBackgrounds": {"default": backdrop},
                 "no_unreachable_walkable": {"reach_roots": roots} if roots else True}
        doc = {"exit": self.exit, **(extra or {})}
        for k, v in (("inspect", self.inspect), ("patches", self.patches), ("sequences", self.sequences),
                     ("scriptedEncounters", self.encounters_), ("keyItemGates", self.gates)):
            if v:
                doc[k] = v
        return self.write(header, entrances, kits=KITS, mats=self.mats, trim=None, quiet=quiet, script=self.script,
                          legend=LEGEND, music=music, extra=doc)
