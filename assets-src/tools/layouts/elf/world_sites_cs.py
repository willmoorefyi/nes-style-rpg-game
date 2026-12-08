"""Elfland's Classic site doors on the world map (docs/CLASSIC_SITES_PLAN.md 7.1 ELF, 7.2; pass CS-2; the design
sheets ~/temp/ff-game/cs2/design/site_06.md .. site_08.md). World cells throughout, pinned by hand on the composed
ground as act 1's are (`a1/world_a1_sites.py`; CS-L38): a composer site would stamp a grass clearing round its cell
(`worldgen/stamps.sites`), which at the Gloam would cut the keep's crag, so these doors change no ground. `world.py`
adds their entrances and transitions after the compose and places the icons, the door stones and the look cells in
its content step, before the spots; their spots are `world_specs/elf.py`'s.

- Site 6, the Moonwell Circle: a birch grove (3x3) on the heath south-east of Elfheim's gate, by the stream off the
  low fells; its door the bottom-middle cell, the arrival below it.
- Site 7, Webwood: a webbed thicket (2x2) on the east edge of the river-cut wood west of the marsh road; its door the
  bottom-right cell, the arrival below it, a bush closing its east side (warp_leaves: one way in).
- Site 8, the Gloam Caverns: a cleft (2x2) drawn over the rock at the head of the tarn valley in the crag's south-east
  arm (no ground written: rule 4; CS-2 fix2 moved it there from beside the Western Keep), its door the grass cell
  under its left column, the tarn west of it and a stone east (one way in, up the valley from the south).
"""
from __future__ import annotations

ENTRANCES = {"elf_moonwell": (142, 221), "elf_webwood": (83, 207), "elf_gloam": (104, 188)}
TRANSITIONS = [
    {"x": 142, "y": 220, "targetMap": "elf-moonwell", "targetEntrance": "arrival"},
    {"x": 83, "y": 206, "targetMap": "elf-webwood", "targetEntrance": "arrival"},
    {"x": 104, "y": 187, "targetMap": "elf-gloam-b1", "targetEntrance": "arrival"},
]


def cs2(piece: str, w: int, h: int) -> list[list[str]]:
    """The parts grid of a CS-2 pack piece (gen/approved/town/cs2_sites; placeholders until the renders arrive)."""
    return [[f"cs2_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]


OBJECTS = [
    {"type": "deco", "name": "cs06_moonwell_grove", "parts": cs2("moonwell_grove", 3, 3), "x": 141, "y": 218,
     "walk_cells": [[1, 2]]},
    {"type": "deco", "name": "cs07_webwood_thicket", "parts": cs2("webwood_thicket", 2, 2), "x": 82, "y": 205,
     "walk_cells": [[1, 1]]},
    {"type": "deco", "name": "cs07_webwood_bush", "parts": [["bush"]], "x": 84, "y": 206},
    # CS-2 fix2 (the user's playtest round 3, item 10): the cleft stands at the head of the tarn valley in the crag's
    # south-east arm, 15 cells and a 39-step walk from the keep's door (it was 4 steps, beside the keep): the valley
    # climbs north from the plain south of the crag past the tarn to it; the lake west of the door and the rock east
    # of it, and a stone on the grass east of the door, leave one way in, from the south
    {"type": "deco", "name": "cs08_gloam_mouth", "parts": cs2("gloam_mouth", 2, 2), "x": 104, "y": 185},
    {"type": "deco", "name": "cs08_gloam_stone_e", "parts": [["boulder"]], "x": 105, "y": 187, "collide": "alpha"},
]
# the clues beside each door (sites.yaml `clues`, lesson L5; user ruling 2026-12-06: a sign or look cell per site)
INSPECT = [
    {"x": 141, "y": 220, "text": ["A ring of birches. Through the trunks you glimpse standing stones,",
                                  "and water shining between them."]},
    {"x": 82, "y": 206, "text": ["Dark trees, their crowns sheeted grey with web.",
                                 "A cart track runs into the gloom under them."]},
    {"x": 105, "y": 187, "text": ["A narrow cleft at the valley's head, under the keep's crag.",
                                  "Cold air and the smell of bats breathe out of it."]},
]
SPOTS = {"elf_s_moonwell": (142, 221), "elf_s_webwood": (83, 207), "elf_s_gloam": (104, 188)}


def entrances() -> dict[str, list[int]]:
    return {e: list(c) for e, c in ENTRANCES.items()}


def transitions() -> list[dict]:
    return [dict(t) for t in TRANSITIONS]


def content(g) -> dict:
    """The doors' objects and look cells; every door and arrival is checked walkable, and the Gloam's icon on rock."""
    errors = [f"site door {e} at {c} is {g[c[1], c[0]]!r}" for e, c in ENTRANCES.items() if g[c[1], c[0]] in "omWr≈"]
    errors += [f"site door at {(t['x'], t['y'])} is {g[t['y'], t['x']]!r}" for t in TRANSITIONS
               if g[t["y"], t["x"]] in "omWr≈"]
    mouth = next(o for o in OBJECTS if o["name"] == "cs08_gloam_mouth")
    errors += [f"the Gloam's cleft at {(mouth['x'] + i, mouth['y'] + j)} is not on rock" for j in range(2) for i in range(2)
               if g[mouth["y"] + j, mouth["x"] + i] != "m"]
    return {"objects": [dict(o) for o in OBJECTS], "inspect": [dict(i) for i in INSPECT], "errors": errors}


def patches() -> list[dict]:
    return []


def ambient() -> list[dict]:
    return []
