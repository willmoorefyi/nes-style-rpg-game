"""Pass CS (docs/CLASSIC_SITES_PLAN.md 6, G2): one floor of a Classic site, like `marsh_common.Floor`. It writes the
site's common fields: the NOTE (Concept, Distinct, Topology) in the header, `encounterChance` 8 with a five-row table
(0 on a quiet map), `canSave`, no `camp`, the `exit` (the EXIT spell's target, the site's door), the dungeon music and
the reachability roots of floors split by doors, drops or levers. Chests come from `site_loot.chest_npc`.

  python3 -I assets-src/tools/layouts/<region>/<script>.py && python3 -I assets-src/tools/build_map.py <map id>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from common import Room  # noqa: E402
from sites import site_rules as RULES  # noqa: E402

KITS = ["temple", "castle", "interior", "town"]
CHANCE = 8                                # FF1's dungeon chance, 8/256 per step (plan 6, Q7)
# CS-1L (lesson L10): the materials of each place type (site_places.json lists what each type may use; sites.yaml
# names every map's type; siteMaterials.test.ts). Every ground a site floor draws (- _ + % W F) has its entry.
CRYPT = {"floor_stone": {"from": "ar_temple_floor_cool", "shade": 1.1},
         "rubble": {"from": "ar_temple_rubble_cool", "shade": 1.1},
         "in_wall_top": {"from": "temple_wall_top", "shade": 0.3},
         "in_wall_face": {"from": "temple_wall_face", "shade": 0.95},
         "floor": {"from": "cobble", "shade": 0.6}, "carpet": {"from": "ar_temple_floor_cool", "shade": 0.85}}
CELLAR = dict(CRYPT)
CAVE = {"floor_stone": {"from": "ar_cave"}, "rubble": {"from": "ar_temple_rubble_cool", "shade": 1.1},
        "in_wall_top": {"from": "temple_wall_top", "shade": 0.35},
        "in_wall_face": {"from": "temple_wall_face", "hue": -170, "sat": 1.3, "shade": 1.0},
        "floor": {"from": "ar_dirt", "shade": 0.8}, "carpet": {"from": "ar_cave", "shade": 0.6}, "water": {"from": "water", "shade": 0.7}}
# a signal tower: warm dressed flags (not the crypt's cold slate), tarred stone walls, a lighter raised dais (`+`)
TOWER = {"floor_stone": {"from": "ar_temple_floor", "shade": 0.95}, "rubble": {"from": "ar_temple_rubble", "shade": 0.95},
         "in_wall_top": {"from": "temple_wall_top", "shade": 0.3},
         "in_wall_face": {"from": "temple_wall_face", "hue": 20, "sat": 0.6, "shade": 0.8},
         "floor": {"from": "ar_wood_floor", "shade": 0.8}, "carpet": {"from": "ar_temple_floor", "shade": 1.15}}
DEN = {"floor_stone": {"from": "ar_dirt", "shade": 0.85}, "rubble": {"from": "ar_temple_rubble_cool", "shade": 0.9},
       "in_wall_top": {"from": "ar_forest", "shade": 0.55}, "in_wall_face": {"from": "temple_wall_face", "hue": -150,
                                                                          "sat": 0.9, "shade": 0.8},
       "carpet": {"from": "ar_cave", "shade": 0.25}, "floor": {"from": "ar_dirt", "shade": 0.7}}
# CS-1L (lesson L1; CS-1 fix CS-L24 for the graves): every interactive prop kind's one shared default inspect line
# (site_props.json); a prop with an inspect cell of its own keeps it
PROPS = json.loads((Path(__file__).with_name("site_props.json")).read_text())["kinds"]
EDGES = {t: rec["edges"] for t, rec in json.loads((Path(__file__).with_name("site_places.json")).read_text())["types"].items()}
PROP_KIND = {part: kind for kind, rec in PROPS.items() for part in rec["parts"]}


def prop_kind(obj: dict) -> str | None:
    """The interactive kind of a placed object (its first part, without the `_<row>_<col>` suffix), or None."""
    first = next((p for row in (obj.get("parts") or []) for p in row if p), None)
    return PROP_KIND.get(re.sub(r"(_\d+)+$", "", first)) if first else None


FLOORS = "-_%+="


def art(piece: str, w: int = 1, h: int = 1, pack: str = "cs1") -> list[list[str]]:
    """The parts grid of a pack piece (gen/approved/town/cs1_sites, cs2_sites: `<pack>_<piece>_<r>_<c>`)."""
    return [[f"{pack}_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]                            # the ground chars that open a wall (a floor-opening patch)
# CS-1 fix: a ruined town house (Rotting Row's ground floor): the interior kit's wood floor and plaster walls, rotted
HOUSE_KITS = ["interior", "town", "castle", "temple"]
HOUSE = {"floor": {"from": "floor", "shade": 0.72, "sat": 0.7}, "in_wall_face": {"from": "in_wall_face", "shade": 0.75, "sat": 0.8},
         "in_wall_top": {"from": "in_wall_top", "shade": 0.6}, "rubble": {"from": "ar_temple_rubble", "shade": 0.85},
         "floor_stone": {"from": "ar_dirt", "shade": 0.75}, "carpet": {"from": "carpet", "shade": 0.5, "sat": 0.6}}
# CS-2: the ELF place types on the CS-2 pack's textures (gen/approved/town/cs2_sites `materials`, cs2_art_cut.py: the
# user-approved Bedrock textures, one file each, swappable); the rubble and the wall tops stay tinted AR materials
# CS-2 fix: the barrow on its matched texture set (the user's ChatGPT render, gen/approved/town/cs2_textures,
# gen/cs2_tex_cut.py): ceiling, face, floor, ground 2 and the rubble decals; every edge is made in code from them
BARROW = {"floor_stone": {"from": "cs2t_barrow_floor"}, "floor": {"from": "cs2t_barrow_floor", "shade": 0.85},
          "carpet": {"from": "cs2t_barrow_ground2"}, "in_wall_face": {"from": "cs2t_barrow_face"},
          "rubble": {"from": "cs2t_barrow_floor"}, "in_wall_top": {"from": "cs2t_barrow_ceiling"}}
GROVE = {"floor_stone": {"from": "cs2_grove_floor"}, "floor": {"from": "ar_temple_floor", "shade": 0.75, "sat": 0.7},
         "carpet": {"from": "cs2_grove_floor", "shade": 0.8}, "in_wall_face": {"from": "cs2_grove_trunk_face"},
         "rubble": {"from": "ar_temple_rubble", "shade": 0.9}, "in_wall_top": {"from": "ar_forest", "hue": 15, "sat": 0.8, "shade": 1.1},
         "water": {"from": "water_calm"}}
WELL_CAVE = {"floor_stone": {"from": "cs2_wellcave_floor"}, "floor": {"from": "cs2_wellcave_floor", "shade": 0.85},
             "carpet": {"from": "cs2_wellcave_floor", "shade": 0.6}, "in_wall_face": {"from": "cs2_wellcave_wall_face"},
             "rubble": {"from": "ar_temple_rubble_cool", "shade": 1.2}, "in_wall_top": {"from": "temple_wall_top", "shade": 0.35},
             "water": {"from": "water_calm"}}
THICKET = {"floor_stone": {"from": "cs2_webwood_floor"}, "floor": {"from": "cs2_webwood_floor", "shade": 1.25},
           "carpet": {"from": "cs2_webwood_floor", "shade": 0.6}, "in_wall_top": {"from": "cs2_webwood_canopy"},
           "in_wall_face": {"from": "cs2_webwood_trunk_face"}, "rubble": {"from": "ar_temple_rubble_cool", "shade": 0.8},
           "water": {"from": "water_calm", "shade": 0.7}}
HOLLOW = {"floor_stone": {"from": "cs2_heartwood_floor"}, "floor": {"from": "cs2_heartwood_floor", "shade": 0.8},
          "carpet": {"from": "cs2_heartwood_floor", "shade": 0.55}, "in_wall_face": {"from": "cs2_heartwood_wall_face"},
          "rubble": {"from": "ar_temple_rubble_cool", "shade": 0.8}, "in_wall_top": {"from": "ar_forest", "sat": 0.4, "shade": 0.45}}
CAVERN = {"floor_stone": {"from": "cs2_gloam_floor"}, "floor": {"from": "cs2_gloam_floor", "shade": 0.8},
          "carpet": {"from": "cs2_gloam_floor", "shade": 0.5}, "in_wall_face": {"from": "cs2_gloam_wall_face"},
          "rubble": {"from": "ar_temple_rubble_cool", "hue": 60, "sat": 0.7, "shade": 0.9},
          "in_wall_top": {"from": "temple_wall_top", "shade": 0.3}, "water": {"from": "water_calm", "shade": 0.6}}
PLACES = {"crypt": (CRYPT, KITS), "cellar": (CELLAR, KITS), "house": (HOUSE, HOUSE_KITS), "tower": (TOWER, KITS),
          "sea_cave": (CAVE, KITS), "den": (DEN, KITS), "barrow": (BARROW, KITS), "grove": (GROVE, KITS),
          "well_cave": (WELL_CAVE, KITS), "thicket": (THICKET, KITS), "hollow": (HOLLOW, KITS), "cavern": (CAVERN, KITS)}
LEGEND = "legend: W wall top  F wall face  - floor  _ path  % rubble  ≈ water"


class SiteFloor(Room):
    """A site map: an Interior grid of solid wall, rooms carved out by the script."""

    def __init__(self, n: int, map_id: str, name: str, w: int, h: int, *, script: str, place: str,
                 exit_to: tuple[str, str]):
        super().__init__(map_id, name, w, h)
        self.n, self.script, self.place = n, script, place
        self.mats, self.kits = PLACES[place]     # CS-1L (L10): the place type picks the materials and the kits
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
                    # CS-2 fix (L17): a face keeps a wall top directly above it
                    if y - k - 1 < 0 or opened[y - k][x] != "W" or opened[y - k - 1][x] != "W":
                        break
                    faces.append([x, y - k])
            if faces:
                rec = {"id": f"{p['id']}_face", "flag": p["flag"], "ground": "F",
                       "cells": sorted(faces, key=lambda c: (c[1], c[0]))}
                if self.face_objects.get(p["id"]):
                    rec["objects"] = self.face_objects[p["id"]]
                out.append(rec)
        return out

    def prop_looks(self) -> tuple[list[dict], list[tuple[int, int]]]:
        """CS-1L (L1): a default inspect cell (its kind's line, `PROPS`) on the foot of every interactive prop that has
        none of its own (an inspect cell on one of its cells, or on a blocked cell beside it), else on another of its
        cells with a free walkable 4-neighbour; and the props skipped for having none (the compiler's rule for an
        inspect cell; siteProps.test.ts then fails)."""
        own = {(c["x"], c["y"]) for c in self.inspect}
        have = set(own)
        taken = {(n["x"], n["y"]) for n in self.npcs}
        for o in self.objects:
            parts = o.get("parts") or [[None]]
            for j, row in enumerate(parts):
                for i, part in enumerate(row):
                    if part and j >= (o.get("above_rows") or 0) and o.get("block") is not False:
                        taken.add((o["x"] + i, o["y"] + j))
        walk = lambda x, y: self.g.inside(x, y) and self.g[x, y] in FLOORS and (x, y) not in taken  # noqa: E731
        self._walk = walk
        out, skipped = [], []
        for o in self.objects:
            kind = prop_kind(o)
            if kind is None:
                continue
            parts = o.get("parts") or [[None]]
            cells = [(o["x"] + i, o["y"] + j) for j, r in enumerate(parts) for i, p in enumerate(r) if p]
            beside = {(x + dx, y + dy) for x, y in cells for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1))}
            if set(cells) & own or any(c in own and not walk(*c) for c in beside - set(cells)):
                continue
            foot = [c for c in cells if c[1] == max(y for _, y in cells)]
            spot = next((c for c in foot + [c for c in cells if c not in foot]
                         if any(walk(c[0] + dx, c[1] + dy) for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1)))), None)
            if spot is None or spot in have:
                skipped.append(cells[-1])
                continue
            out.append({"x": spot[0], "y": spot[1], "text": list(PROPS[kind]["text"])})
            have.add(spot)
        return out, skipped

    def write_floor(self, header: str, entrances: dict, *, table: list[dict] | None, roots: list | None = None,
                    backdrop: str = "temple", extra: dict | None = None, music: str = "dungeon"):
        """`table`: the floor's five rows (None: a quiet map, chance 0). `roots`: the entrances (names or cells) the
        compiler's reachability check also starts from (areas behind levers and drops; the solver proves them)."""
        quiet = {"encounterChance": CHANCE if table else 0, **({"encounters": table} if table else {}),
                 "battleBackgrounds": {"default": backdrop},
                 "no_unreachable_walkable": {"reach_roots": roots} if roots else True}
        doc = {"exit": self.exit, "face_phase": "band_top", "edge_blend": EDGES[self.place], **(extra or {})}   # L18, L19
        RULES.fix_faces(self.g)                                                  # CS-2 fix: L17
        self.patches = [p for p in self.patches if not p["id"].endswith("_face")]
        RULES.poses(self.objects + [o for p in self.patches for o in p.get("objects") or []], self.id)   # L14
        RULES.solid_states(self.objects, self.patches)                           # L15
        self.patches += self.opening_faces()
        props, skipped = self.prop_looks()
        self.inspect = self.inspect + props
        self.inspect += RULES.spread_looks(self.objects, self.inspect, self._walk)   # L16
        if skipped:
            print(f"{self.id}: interactive props without a walkable neighbour (no default inspect): {skipped}")
        for k, v in (("inspect", self.inspect), ("patches", self.patches), ("sequences", self.sequences),
                     ("scriptedEncounters", self.encounters_), ("keyItemGates", self.gates)):
            if v:
                doc[k] = v
        return self.write(header, entrances, kits=self.kits, mats=self.mats, trim=None, quiet=quiet, script=self.script,
                          legend=LEGEND, music=music, extra=doc)
