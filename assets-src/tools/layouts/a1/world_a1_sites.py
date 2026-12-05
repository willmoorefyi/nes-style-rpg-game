"""Act 1's Classic sites on the world map (docs/CLASSIC_SITES_PLAN.md 7.1 A1, 7.2 item 1; pass CS-1).

Every cell is Cornelia-relative (world = CORNELIA_NW + rel), unscaled, like `world_a1_pins.py`, which stays the
frozen pass-W data module (the sites are never added to its OBJECTS, so `a1Pins` and `a1Sites` are unchanged).
`world.py` places this module's doors, objects, spots and the causeway patch through its content step, beside the
harbours' (`world_a1_sites.content`), and `world_specs/a1.grids` stamps the cove islet (`ISLET`, with its causeway
water and a ring of open water) into act 1's template as kept cells, before ownership and zones, so the islet is a1's
land and its walkable cells fall to act 1's map default table (`coverage`).

- Site 1, Erdrick's Crypt: a stair cell in the tomb's clearing, one cell east of the tomb's road end, under the
  altar's east half (the east pocket, so the tomb's promise holds: reached only over the east footbridge).
- Site 3, the beacon tower and the cove: the squat signal tower on the grass south of Pravoka's scarp, below the
  harbour (outside the kept rectangle, the channel and the scarp); the cove's cave mouth on an islet in the Aldi
  three cells off the shore below the tower, joined to it by the causeway patch `a1_cs03_causeway` on CS03_BEACON (three
  Bridge cells across open water: no water is cut off, so the element's pocket is empty).
- Site 4, Howling Hollow: a den mouth in the clearing of the forest west of Cornelia's west road.
"""
from __future__ import annotations

from worldgen import spec as S

# the doors: entrance (the arrival when the party leaves the site) and transition cells, rel
ENTRANCES = {"a1_crypt": (22, -3), "a1_lighthouse": (53, -1), "a1_cove": (54, 9), "a1_hollow": (-15, -1)}
TRANSITIONS = [
    {"x": 23, "y": -3, "targetMap": "a1-erdrick-crypt-b1", "targetEntrance": "arrival"},
    {"x": 53, "y": -2, "targetMap": "a1-lighthouse-1f", "targetEntrance": "arrival"},
    {"x": 54, "y": 8, "targetMap": "a1-cove-b1", "targetEntrance": "islet"},
    {"x": -15, "y": -2, "targetMap": "a1-howling-hollow", "targetEntrance": "arrival"},
]
# placeholder art (plan 9.2, pack `cs1`): the temple kit's stairwell, the shared tower and cave mouth icons
OBJECTS = [
    # one cell between the tomb's road end and its east flowers (the clearing has no free 2x2)
    {"type": "deco", "name": "cs01_crypt_stair", "parts": [["stairwell_0_0"]], "x": 23, "y": -3, "walk_cells": [[0, 0]]},
    {"type": "deco", "name": "cs03_beacon_tower", "parts": [["tower_icon_0_0", "tower_icon_0_1"], ["tower_icon_1_0", "tower_icon_1_1"],
                                                           ["tower_icon_2_0", "tower_icon_2_1"]],
     "x": 53, "y": -4, "collide": "alpha", "walk_cells": [[0, 2]]},
    {"type": "deco", "name": "cs03_cove_mouth", "parts": [["cave_mouth_icon_0_0", "cave_mouth_icon_0_1"], ["cave_mouth_icon_1_0", "cave_mouth_icon_1_1"]],
     "x": 54, "y": 7, "offset": [-24, 0], "walk_cells": [[0, 1]]},
    {"type": "deco", "name": "cs04_hollow_mouth", "parts": [["cave_mouth_icon_0_0", "cave_mouth_icon_0_1"], ["cave_mouth_icon_1_0", "cave_mouth_icon_1_1"]],
     "x": -15, "y": -3, "offset": [-24, 0], "walk_cells": [[0, 1]]},
    # the two doors on the shore and the islet keep one way in (the warp_leaves rule of the chunks they share with FIRE)
    {"type": "deco", "name": "cs03_tower_stone", "parts": [["boulder"]], "x": 52, "y": -2, "collide": "alpha"},
    {"type": "deco", "name": "cs04_hollow_bush", "parts": [["bush"]], "x": -16, "y": -2},
    {"type": "deco", "name": "cs03_cove_stone", "parts": [["boulder"]], "x": 53, "y": 8, "collide": "alpha"},
]
INSPECT = [
    {"x": 54, "y": -4, "text": ["A squat signal tower of tarred stone, its brazier cage black with old soot.",
                                "Pravoka's fishers say the beacon has not burned since the pirates came."]},
]
SPOTS = {"a1_s_crypt": {"at": (22, -3), "kind": "land"}, "a1_s_lighthouse": {"at": (53, -1), "kind": "land"},
         "a1_s_cove": {"at": (54, 9), "kind": "land"}, "a1_s_hollow": {"at": (-15, -1), "kind": "land"}}
# the cove islet (18 cells), the shore cell the causeway leaves from and the causeway's three Water cells
ISLET = [(x, 6) for x in range(52, 56)] + [(x, y) for y in (7, 8) for x in range(51, 56)] + [(x, 9) for x in range(52, 56)]
SHORE = (53, 2)
CAUSEWAY = [(53, 3), (53, 4), (53, 5)]
CAUSEWAY_FLAG = "CS03_BEACON"


def ring() -> list[tuple[int, int]]:
    """The open water kept round the islet and the causeway (rows south of the shore only)."""
    body = set(ISLET) | set(CAUSEWAY)
    out = {(x + dx, y + dy) for x, y in body for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    return sorted(c for c in out - body if c[1] > SHORE[1])


def keep_cells() -> dict[tuple[int, int], str]:
    """rel cell -> kept template char: the islet grass, the shore sand, the causeway and ring water."""
    out = {c: "o" for c in ring() + CAUSEWAY}
    out.update({c: "." for c in ISLET})
    out[SHORE] = "s"
    return out


def _w(c) -> tuple[int, int]:
    return tuple(int(v) for v in S.world(c))


def entrances() -> dict[str, list[int]]:
    return {e: list(_w(c)) for e, c in ENTRANCES.items()}


def transitions() -> list[dict]:
    return [{**t, "x": _w((t["x"], t["y"]))[0], "y": _w((t["x"], t["y"]))[1]} for t in TRANSITIONS]


def patch() -> dict:
    """The causeway patch (M13): Bridge while the beacon burns."""
    return {"id": "a1_cs03_causeway", "flag": CAUSEWAY_FLAG, "ground": "=", "cells": [list(_w(c)) for c in CAUSEWAY]}


def content(g) -> dict:
    """The sites' objects and inspect cells at their world cells; every door cell is checked walkable."""
    objs = [{**o, "x": _w((o["x"], o["y"]))[0], "y": _w((o["x"], o["y"]))[1]} for o in OBJECTS]
    insp = [{**i, "x": _w((i["x"], i["y"]))[0], "y": _w((i["x"], i["y"]))[1]} for i in INSPECT]
    errors = [f"site door {e} at {_w(c)} is {g[_w(c)[1], _w(c)[0]]!r}" for e, c in ENTRANCES.items()
              if g[_w(c)[1], _w(c)[0]] in "omWr≈"]
    return {"objects": objs, "inspect": insp, "errors": errors}
