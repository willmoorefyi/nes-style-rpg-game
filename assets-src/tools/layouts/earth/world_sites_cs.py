"""The EARTH region's Classic site doors on the world map (docs/CLASSIC_SITES_PLAN.md 7.1 EARTH, 7.2; pass CS-3; the
user-approved design sheets ~/temp/ff-game/cs3/design/site_09.md, site_11.md, site_28.md). World cells throughout,
pinned by hand on the composed ground as Elfland's are (`elf/world_sites_cs.py`, CS-L38): no ground is written in any
mask (rule 7.2-4), so `walls`, `barriers` and `ranges` print the same cuts. `world.py` adds the entrances and
transitions after the compose and places the icons and look cells in its content step; it adds the spots
after the compose too (`LATE_SPOTS`).

- Site 9, the Duergar Deepmine: a timbered mine mouth (2x2) on the Duergar range's west face, north of the dwarf hall
  up the miners' track (24 steps from the hall's door); its door the forest cell west of its top row (the arrival below the door). Boarded until
  CANAL_OPEN (index Q2): the door's transition needs the flag, and a patch on it draws the planks gone.
- Site 28, Nerrick's Millrace: a dwarf culvert arch (2x2) on the hogback's west foot, 13 steps south-west of the hall;
  its door the grass cell west of its bottom row. Silted and grated until CANAL_OPEN, then burst.
- Site 11, the Basilisk Mire: a reed gap (2x2) on the grass of the cape's lake shore, 24 steps north-west of the
  Giant's Tunnel's west mouth (past the S12 giant); its door the icon's bottom-left cell (a trodden way in).
"""
from __future__ import annotations

CANAL = "CANAL_OPEN"
ENTRANCES = {"ert_deepmine": (99, 99), "ert_millrace": (87, 122), "ert_mire": (14, 159)}
TRANSITIONS = [
    {"x": 99, "y": 98, "targetMap": "ert-deepmine-b1", "targetEntrance": "arrival", "requiredFlag": CANAL},
    {"x": 88, "y": 122, "targetMap": "ert-millrace-b1", "targetEntrance": "arrival", "requiredFlag": CANAL},
    {"x": 14, "y": 158, "targetMap": "ert-basilisk-mire", "targetEntrance": "arrival"},
]
MOUTH, CULVERT, GAP = (100, 98), (89, 121), (14, 157)


def cs3(piece: str, w: int, h: int) -> list[list[str]]:
    """The parts grid of a CS-3 pack piece (gen/approved/town/cs3_sites)."""
    return [[f"cs3_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]


OBJECTS = [
    {"type": "deco", "name": "cs09_deepmine_mouth", "parts": cs3("deepmine_mouth_boarded", 2, 2), "x": MOUTH[0], "y": MOUTH[1]},
    {"type": "deco", "name": "cs28_millrace_culvert", "parts": cs3("culvert_silted", 2, 2), "x": CULVERT[0], "y": CULVERT[1]},
    {"type": "deco", "name": "cs11_mire_reed_gap", "parts": cs3("mire_reed_gap", 2, 2), "x": GAP[0], "y": GAP[1],
     "walk_cells": [[0, 1]]},
    # every door a doorway with one open side, its arrival (overworldLayout OW-2): copses on the other forest cells
    {"type": "deco", "name": "cs09_door_west", "parts": [["tree_clump"]], "x": MOUTH[0] - 2, "y": MOUTH[1]},
    {"type": "deco", "name": "cs09_door_north", "parts": [["tree_clump"]], "x": MOUTH[0] - 1, "y": MOUTH[1] - 1},
    {"type": "deco", "name": "cs11_door_west", "parts": [["tree_clump"]], "x": GAP[0] - 1, "y": GAP[1] + 1},
]
# the clues beside each door (sites.yaml `clues`, lesson L5); the two story-gated doors say why they are shut
INSPECT = [
    {"x": MOUTH[0], "y": MOUTH[1], "text": [
        {"condition": CANAL, "text": ["DUERGAR DEEPMINE. Ride the lines. Mind the blasting.",
                                      "The planks that barred the adit lie split on the spoil heap."]},
        {"text": ["Planks nailed across the adit, and a dwarf rune: CLOSED BY ORDER OF THE HALL."]}]},
    {"x": CULVERT[0], "y": CULVERT[1] + 1, "text": [
        {"condition": CANAL, "text": ["THE MILLRACE. Low water to walk the bed. High water to cross.",
                                      "The grate hangs burst from its hinges; the race beyond runs dry."]},
        {"text": ["Silt to the arch's crown behind a rusted grate.", "Water trickles somewhere behind it."]}]},
    {"x": GAP[0] + 1, "y": GAP[1] + 1, "text": ["BASILISK MIRE. A fen-folk boundary stone: an open eye, and under it a closed eye."]},
]
# CS-3: added after the compose (world.py), not composer pins: a spot is a kept cell the massifs' flanks avoid, so a
# pin here would shave the Duergar range's flank and change its cut (rule 7.2-4)
LATE_SPOTS = {"ert_s_deepmine": ENTRANCES["ert_deepmine"], "ert_s_millrace": ENTRANCES["ert_millrace"],
         "ert_s_mire": ENTRANCES["ert_mire"]}


def entrances() -> dict[str, list[int]]:
    return {e: list(c) for e, c in ENTRANCES.items()}


def transitions() -> list[dict]:
    return [dict(t) for t in TRANSITIONS]


def content(g) -> dict:
    """The doors' objects and look cells; every door and arrival is checked walkable, the two icons on rock."""
    errors = [f"site door {e} at {c} is {g[c[1], c[0]]!r}" for e, c in ENTRANCES.items() if g[c[1], c[0]] in "omWr≈"]
    errors += [f"site door at {(t['x'], t['y'])} is {g[t['y'], t['x']]!r}" for t in TRANSITIONS
               if g[t["y"], t["x"]] in "omWr≈"]
    for x, y in (MOUTH, CULVERT):
        errors += [f"the EARTH site icon at {(x + i, y + j)} is not on rock" for j in (0, 1) for i in (0, 1)
                   if g[y + j, x + i] != "m"]
    errors += [f"the door copse at {(o['x'], o['y'])} is on {g[o['y'], o['x']]!r}, not forest" for o in OBJECTS
               if o.get("name", "").endswith(("_west", "_north")) and g[o["y"], o["x"]] != "f"]
    return {"objects": [dict(o) for o in OBJECTS], "inspect": [dict(i) for i in INSPECT], "errors": errors}


def patches() -> list[dict]:
    """CANAL_OPEN (index Q2): the Deepmine's planks gone and the Millrace's grate burst. The icons stay on rock, so the
    terrain is unchanged (mountain, as the icon blocks it)."""
    out = []
    for pid, (x, y), piece in (("ert_cs09_mouth_open", MOUTH, "deepmine_mouth_open"),
                               ("ert_cs28_culvert_burst", CULVERT, "culvert_burst")):
        out.append({"id": pid, "flag": CANAL, "ground": "m", "cells": [[x + i, y + j] for j in (0, 1) for i in (0, 1)],
                    "objects": [{"type": "deco", "parts": cs3(piece, 2, 2), "x": x, "y": y}]})
    return out


def ambient() -> list[dict]:
    return []
