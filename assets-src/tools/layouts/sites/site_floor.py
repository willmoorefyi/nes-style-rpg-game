"""Pass CS (docs/CLASSIC_SITES_PLAN.md 6, G2): one floor of a Classic site, like `marsh_common.Floor`: the NOTE in the
header, `encounterChance` 8 with a five-row table (0 when quiet), `canSave`, no `camp`, the `exit`, the dungeon music and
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
from sites import site_rules as RULES, site_walls as WALLS  # noqa: E402
from sites.site_places_cs3 import PLACES_CS3  # noqa: E402
from sites.site_places_cs4 import PLACES_CS4  # noqa: E402
from sites.site_places_cs5 import HUT_CS5, PLACES_CS5  # noqa: E402  (CS-3 EARTH, CS-4 FIRE, CS-5 ORDEAL and the hut)
from sites.site_places_cs7 import PLACES_CS6, PLACES_CS7  # noqa: E402  (CS-6 WATER, CS-7 WIND)
from sites.site_places_ice import PLACES_ICE  # noqa: E402  (playtest fix 4: the Ice Cavern, a classic dungeon)

KITS = ["temple", "castle", "interior", "town"]
CHANCE = 8                                # FF1's dungeon chance, 8/256 per step (plan 6, Q7)
# CS-1L (lesson L10): the materials of each place type (site_places.json lists what each type may use; sites.yaml
# names every map's type; siteMaterials.test.ts). Every ground a site floor draws (- _ + % W F) has its entry.
# CS art (2026-12-08): A1's crypt and cellar on their matched texture sets (09_crypt, 10_cellar; gen/cs2_tex_cut.py):
# ceiling, face, floor (`-`), ground 2 (`_`) and their own rubble decals (E7), replacing the AR temple materials
def _set(place: str, ground2: str) -> dict:
    """A matched set's materials: `-` the floor and the ground-2 char the set's second ground (the pack's layout)."""
    m = {"floor_stone": {"from": f"cs2t_{place}_floor"}, "rubble": {"from": f"cs2t_{place}_floor"},
         "in_wall_top": {"from": f"cs2t_{place}_ceiling"}, "in_wall_face": {"from": f"cs2t_{place}_face"},
         "floor": {"from": f"cs2t_{place}_floor", "shade": 0.85}, "carpet": {"from": f"cs2t_{place}_floor", "shade": 0.85}}
    m[{"_": "floor", "+": "carpet"}[ground2]] = {"from": f"cs2t_{place}_ground2"}
    return m


CRYPT = _set("crypt", "_")
CELLAR = _set("cellar", "_")
# CS-2 fix: the sea cave on its matched texture set (07_sea_cave, gen/approved/town/cs2_textures)
CAVE = {"floor_stone": {"from": "cs2t_sea_cave_floor"}, "rubble": {"from": "cs2t_sea_cave_floor"},
        "in_wall_top": {"from": "cs2t_sea_cave_ceiling"}, "in_wall_face": {"from": "cs2t_sea_cave_face"},
        "floor": {"from": "cs2t_sea_cave_ground2"}, "carpet": {"from": "cs2t_sea_cave_floor", "shade": 0.6},
        "water": {"from": "cs2t_sea_cave_water"}}
# a signal tower on its matched set (12_tower): warm dressed flags, tarred stone walls, the brazier platform (`+`).
# Beacon-2x3 (the user's playtest of 3F, 2026-12-08): the platform is the set's own floor (same stones, in the floor's
# phase) under a pool of warm light (E8, `edges.pool` in site_places.json), as before the CS art import; the set's
# ground 2 stays in the set, unused here
TOWER = {**_set("tower", "+"), "carpet": {"from": "cs2t_tower_floor"}}
# CS-2 fix: the den on its matched texture set (08_den): the canopy, the earth bank, the floor, the bedding (`+`)
DEN = {"floor_stone": {"from": "cs2t_den_floor"}, "rubble": {"from": "cs2t_den_floor"},
       "in_wall_top": {"from": "cs2t_den_ceiling"}, "in_wall_face": {"from": "cs2t_den_face"},
       "carpet": {"from": "cs2t_den_ground2"}, "floor": {"from": "cs2t_den_floor", "shade": 0.85}}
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
# CS art (2026-12-08): on its matched set (11_house): the boards (`_`), the bare earth (`-`), fieldstone between tarred
# posts; a rubble cell is the boards with the set's decals; the carpet stays the interior kit's, tinted
HOUSE = {"floor": {"from": "cs2t_house_floor"}, "floor_stone": {"from": "cs2t_house_ground2"},
         "in_wall_face": {"from": "cs2t_house_face"}, "in_wall_top": {"from": "cs2t_house_ceiling"},
         "rubble": {"from": "cs2t_house_floor"}, "carpet": {"from": "carpet", "shade": 0.5, "sat": 0.6}}
# CS-2: the ELF place types on the CS-2 pack's textures (gen/approved/town/cs2_sites `materials`, cs2_art_cut.py: the
# user-approved Bedrock textures, one file each, swappable); the rubble and the wall tops stay tinted AR materials
# CS-2 fix: the barrow, the grove, the well cave, the thicket, the hollow and the cavern on their matched texture sets (the user's ChatGPT render, gen/approved/town/cs2_textures,
# gen/cs2_tex_cut.py): ceiling, face, floor, ground 2 and the rubble decals; every edge is made in code from them
BARROW = {"floor_stone": {"from": "cs2t_barrow_floor"}, "floor": {"from": "cs2t_barrow_floor", "shade": 0.85},
          "carpet": {"from": "cs2t_barrow_ground2"}, "in_wall_face": {"from": "cs2t_barrow_face"},
          "rubble": {"from": "cs2t_barrow_floor"}, "in_wall_top": {"from": "cs2t_barrow_ceiling"}}
GROVE = {"floor_stone": {"from": "cs2t_grove_floor"}, "floor": {"from": "cs2t_grove_ground2"},
         "carpet": {"from": "cs2t_grove_floor", "shade": 0.8}, "in_wall_face": {"from": "cs2t_grove_face"},
         "rubble": {"from": "cs2t_grove_floor"}, "in_wall_top": {"from": "cs2t_grove_ceiling"},
         "water": {"from": "cs2t_grove_water"}}
WELL_CAVE = {"floor_stone": {"from": "cs2t_well_cave_floor"}, "floor": {"from": "cs2t_well_cave_ground2"},
             "carpet": {"from": "cs2t_well_cave_floor", "shade": 0.6}, "in_wall_face": {"from": "cs2t_well_cave_face"},
             "rubble": {"from": "cs2t_well_cave_floor"}, "in_wall_top": {"from": "cs2t_well_cave_ceiling"},
             "water": {"from": "cs2t_well_cave_water"}}
THICKET = {"floor_stone": {"from": "cs2t_thicket_floor"}, "floor": {"from": "cs2t_thicket_ground2"},
           "carpet": {"from": "cs2t_thicket_floor", "shade": 0.6}, "in_wall_top": {"from": "cs2t_thicket_ceiling"},
           "in_wall_face": {"from": "cs2t_thicket_face"}, "rubble": {"from": "cs2t_thicket_floor"},
           "water": {"from": "water_calm", "shade": 0.7}}
HOLLOW = {"floor_stone": {"from": "cs2t_hollow_floor"}, "floor": {"from": "cs2t_hollow_ground2"},
          "carpet": {"from": "cs2t_hollow_floor", "shade": 0.55}, "in_wall_face": {"from": "cs2t_hollow_face"},
          "rubble": {"from": "cs2t_hollow_floor"}, "in_wall_top": {"from": "cs2t_hollow_ceiling"}}
CAVERN = {"floor_stone": {"from": "cs2t_cavern_floor"}, "floor": {"from": "cs2t_cavern_floor", "shade": 0.8},
          "carpet": {"from": "cs2t_cavern_ground2"}, "in_wall_face": {"from": "cs2t_cavern_face"},
          "rubble": {"from": "cs2t_cavern_floor"}, "in_wall_top": {"from": "cs2t_cavern_ceiling"},
          "water": {"from": "cs2t_cavern_water"}}
PLACES = {"crypt": (CRYPT, KITS), "cellar": (CELLAR, KITS), "house": (HOUSE, HOUSE_KITS), "tower": (TOWER, KITS),
          "sea_cave": (CAVE, KITS), "den": (DEN, KITS), "barrow": (BARROW, KITS), "grove": (GROVE, KITS),
          "well_cave": (WELL_CAVE, KITS), "thicket": (THICKET, KITS), "hollow": (HOLLOW, KITS), "cavern": (CAVERN, KITS),
          **{t: (m, KITS) for t, m in {**PLACES_CS3, **PLACES_CS4, **PLACES_CS5, **PLACES_CS6, **PLACES_CS7, **PLACES_ICE}.items()}, "hut": (HUT_CS5, HOUSE_KITS)}
LEGEND = "legend: W wall top  F wall face  - floor  _ path  % rubble  ≈ water"


class SiteFloor(Room):
    """A site map: an Interior grid of solid wall, rooms carved out by the script."""
    site = True                        # False: a classic dungeon floor (layouts/classic), not a site map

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
              terrain: int | None = None, face_objects: list | None = None, flow: dict | None = None) -> None:
        """A terrain patch while `flag` is set (a crypt door, a false wall): its cells take `ground`. `terrain` (a
        TerrainType) keeps a solid cell solid under a repainted prop (a beacon lit: CS-1 fix)."""
        rec = {"id": pid, "flag": flag, "ground": ground, "cells": [list(c) for c in cells],
               **({"terrain": terrain} if terrain is not None else {}), **({"objects": objects} if objects else {}),
               **({"flow": flow} if flow else {})}     # CS-L146: `flow` drawn in from its `from` over `ms` (renderer)
        self.face_objects[pid] = list(face_objects or [])   # drawn on the opening's faces (an open slab, CS-1 art)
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

    def prop_looks(self, rails: frozenset = frozenset()) -> tuple[list[dict], list[tuple[int, int]]]:
        """CS-1L (L1): a default inspect cell (its kind's line, `PROPS`) on the foot of every interactive prop that has
        none of its own (an inspect cell on one of its cells, or on a blocked cell beside it), else on another of its
        cells with a free walkable 4-neighbour; and the props skipped for having none (the compiler's rule for an
        inspect cell; siteProps.test.ts then fails). A prop wholly on `rails` (M5's ride-only cells) is never beside
        the hero: it takes none."""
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
            if all(c in rails and c in taken for c in cells):
                continue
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
                    backdrop: str = "temple", extra: dict | None = None, music: str = "dungeon", chance: int | None = None):
        """`table`: the floor's five rows (None: quiet). `roots`: the entrances (names or cells) the compiler's
        reachability also starts from (behind levers and drops). `chance`: None = CHANCE with a table, else 0."""
        RULES.fix_faces(self.g)                                                  # CS-2 fix: L17
        extra = dict(extra or {})
        if (k := WALLS.top_deficit(self.g)):                                     # CS-2 fix2: L23
            WALLS.pad_top(self, k, entrances, extra)
            roots = [[r[0], r[1] + k] if isinstance(r, list) else r for r in roots or []] or None
            print(f"{self.id}: {k} wall row(s) added on top (L23); every place moved down {k}")
        quiet = {"encounterChance": (CHANCE if table else 0) if chance is None else chance, **({"encounters": table} if table else {}),
                 "battleBackgrounds": {"default": backdrop},
                 "no_unreachable_walkable": {"reach_roots": roots} if roots else True}
        doc = {"exit": self.exit, "face_phase": "band_top", "edge_blend": EDGES[self.place], **extra,   # L18, L19
               **({"refusals": self.refusals} if getattr(self, "refusals", None) else {}),   # CS-L172, site_refusals
               **({"noCanoe": True} if self.site else {})}   # CS-L70: a site's lava, sand, water are gates, not rivers
        bad = WALLS.thicken(self, entrances)                                     # CS-2 fix2: L23, L25
        if bad:
            raise SystemExit(f"{self.id}: walls too thin to hold a 2-row face, and no free row to grow into: {bad}")
        self.patches = [p for p in self.patches if not p["id"].endswith("_face")]
        RULES.poses(self.objects + [o for p in self.patches for o in p.get("objects") or []], self.id)   # L14
        RULES.solid_states(self.objects, self.patches, self.npcs, self.g)         # L15, CS-L143
        self.patches += self.opening_faces()
        props, skipped = self.prop_looks(frozenset(tuple(c) for r in extra.get("conveyors") or [] for c in r["path"][1:]))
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
