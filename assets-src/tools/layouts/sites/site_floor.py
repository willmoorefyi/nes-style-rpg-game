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
# CS-1 fix: the grave props a site map's inspect cells default to (one shared response per kind); a prop with its own
# inspect cell keeps it
GRAVES = {
    "cs1_sarcophagus": ["A stone sarcophagus, its lid carved with a sword and a shepherd's crook.", "The name on it has worn away."],
    "ar_stone_coffin": ["A stone coffin, its lid carved with a sleeping figure.", "The name on it has worn away."],
    "ar_sealed_coffin": ["A coffin bound shut with bands of iron.", "Whoever lies inside was not meant to come out."],
}
FLOORS = "-_%+="


def art(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a CS-1 pack piece (gen/approved/town/cs1_sites: `cs1_<piece>_<r>_<c>`)."""
    return [[f"cs1_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]                            # the ground chars that open a wall (a floor-opening patch)
# CS-1 fix: a ruined town house (Rotting Row's ground floor): the interior kit's wood floor and plaster walls, rotted
HOUSE_KITS = ["interior", "town", "castle", "temple"]
HOUSE = {"floor": {"from": "floor", "shade": 0.72, "sat": 0.7}, "in_wall_face": {"from": "in_wall_face", "shade": 0.75, "sat": 0.8},
         "in_wall_top": {"from": "in_wall_top", "shade": 0.6}, "rubble": {"from": "ar_temple_rubble", "shade": 0.85},
         "floor_stone": {"from": "ar_dirt", "shade": 0.75}, "carpet": {"from": "carpet", "shade": 0.5, "sat": 0.6}}
LEGEND = "legend: W wall top  F wall face  - floor  _ path  % rubble  ≈ water"


class SiteFloor(Room):
    """A site map: an Interior grid of solid wall, rooms carved out by the script."""

    def __init__(self, n: int, map_id: str, name: str, w: int, h: int, *, script: str, mats: dict | None = None,
                 exit_to: tuple[str, str], kits: list[str] | None = None):
        super().__init__(map_id, name, w, h)
        self.n, self.script, self.mats, self.kits = n, script, mats or CRYPT, kits or KITS
        self.exit = {"map": exit_to[0], "entrance": exit_to[1]}
        self.inspect: list[dict] = []
        self.patches: list[dict] = []
        self.sequences: list[dict] = []
        self.encounters_: list[dict] = []
        self.gates: list[dict] = []
        self.face_objects: dict[str, list] = {}

    def look(self, x: int, y: int, *lines: str, **lever) -> None:
        """An inspect cell (two plain lines, the repo's style); `lever` adds M2's fields."""
        self.inspect.append({"x": x, "y": y, "text": list(lines), **lever})

    def patch(self, pid: str, flag: str, cells: list[tuple[int, int]], ground: str = "-", objects: list | None = None,
              terrain: int | None = None, face_objects: list | None = None) -> None:
        """A terrain patch while `flag` is set (a crypt door, a false wall): its cells take `ground`. `terrain` (a
        TerrainType) keeps a solid cell solid under a repainted prop (a beacon lit: CS-1 fix)."""
        rec = {"id": pid, "flag": flag, "ground": ground, "cells": [list(c) for c in cells]}
        if terrain is not None:
            rec["terrain"] = terrain
        self.face_objects[pid] = list(face_objects or [])   # drawn on the opening's faces (an open slab, CS-1 art)
        if objects:
            rec["objects"] = objects
        self.patches.append(rec)

    def boss(self, x: int, y: int, enemies: list[str], message: str) -> None:
        self.encounters_.append({"x": x, "y": y, "enemyIds": enemies, "flag": f"CS{self.n:02d}_BOSS", "isBoss": True,
                                 "message": message})

    def opening_faces(self) -> list[dict]:
        """CS-1 fix: each floor-opening patch's companion face patch. An opened cell shows the wall above it as a
        2-row face, as `Grid.faces(2)` would have made it had the passage been carved: on the grid with the patch
        applied, up to 2 wall tops (`W`) above each opened cell become faces (`F`), stopping at a non-`W` cell. The
        face cells are a second patch on the same flag (`<pid>_face`, ground `F`, a wall like `W`, so collision is
        unchanged)."""
        out = []
        for p in self.patches:
            if p.get("ground") not in FLOORS or p["id"].endswith("_face") or "terrain" in p:
                continue
            opened = [row[:] for row in self.g.g]
            for x, y in p["cells"]:
                opened[y][x] = p["ground"]
            faces = []
            for x, y in p["cells"]:
                for k in (1, 2):
                    if y - k < 0 or opened[y - k][x] != "W":
                        break
                    faces.append([x, y - k])
            if faces:
                rec = {"id": f"{p['id']}_face", "flag": p["flag"], "ground": "F",
                       "cells": sorted(faces, key=lambda c: (c[1], c[0]))}
                if self.face_objects.get(p["id"]):
                    rec["objects"] = self.face_objects[p["id"]]
                out.append(rec)
        return out

    def grave_looks(self) -> tuple[list[dict], list[tuple[int, int]]]:
        """CS-1 fix: a default inspect cell on the foot of every grave prop (`GRAVES`) that has none of its own, and the
        grave cells skipped for having no walkable 4-neighbour (the compiler's rule for an inspect cell)."""
        have = {(c["x"], c["y"]) for c in self.inspect}
        taken = {(n["x"], n["y"]) for n in self.npcs}
        for o in self.objects:
            parts = o.get("parts") or [[None]]
            for j, row in enumerate(parts):
                for i, part in enumerate(row):
                    if part and j >= (o.get("above_rows") or 0) and o.get("block") is not False:
                        taken.add((o["x"] + i, o["y"] + j))
        out, skipped = [], []
        for o in self.objects:
            parts = o.get("parts") or [[None]]
            kind = next((k for k in GRAVES if (parts[0][0] or "").startswith(k + "_")), None)
            if kind is None:
                continue
            cells = {(o["x"] + i, o["y"] + j) for j, r in enumerate(parts) for i, _ in enumerate(r)}
            if cells & have:
                continue
            fx, fy = o["x"], o["y"] + len(parts) - 1
            near = [(fx + dx, fy + dy) for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1))
                    if self.g.inside(fx + dx, fy + dy) and self.g[fx + dx, fy + dy] in FLOORS and (fx + dx, fy + dy) not in taken]
            if not near:
                skipped.append((fx, fy))
                continue
            out.append({"x": fx, "y": fy, "text": list(GRAVES[kind])})
            have |= cells
        return out, skipped

    def write_floor(self, header: str, entrances: dict, *, table: list[dict] | None, roots: list | None = None,
                    backdrop: str = "temple", extra: dict | None = None, music: str = "dungeon"):
        """`table`: the floor's five rows (None: a quiet map, chance 0). `roots`: the entrances (names or cells) the
        compiler's reachability check also starts from (areas behind levers and drops; the solver proves them)."""
        quiet = {"encounterChance": CHANCE if table else 0, **({"encounters": table} if table else {}),
                 "battleBackgrounds": {"default": backdrop},
                 "no_unreachable_walkable": {"reach_roots": roots} if roots else True}
        doc = {"exit": self.exit, **(extra or {})}
        self.patches = [p for p in self.patches if not p["id"].endswith("_face")]
        self.patches += self.opening_faces()
        graves, skipped = self.grave_looks()
        self.inspect = self.inspect + graves
        if skipped:
            print(f"{self.id}: grave props without a walkable neighbour (no default inspect): {skipped}")
        for k, v in (("inspect", self.inspect), ("patches", self.patches), ("sequences", self.sequences),
                     ("scriptedEncounters", self.encounters_), ("keyItemGates", self.gates)):
            if v:
                doc[k] = v
        return self.write(header, entrances, kits=self.kits, mats=self.mats, trim=None, quiet=quiet, script=self.script,
                          legend=LEGEND, music=music, extra=doc)
