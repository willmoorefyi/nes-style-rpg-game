"""The WATER region's Classic site doors on the world map (docs/CLASSIC_SITES_PLAN.md 7.1 WATER, 7.2; pass CS-6; the
self-approved design sheets ~/temp/ff-game/cs6/design/site_20.md, site_21.md, site_26.md, under the user's 2026-12-09
ruling). World cells throughout, pinned by hand on the composed ground as the other regions' are (CS-L38, CS-L56): no
ground is written in any mask (rule 7.2-4), so `walls`, `barriers` and `ranges` print the same cuts. `world.py` adds
the entrances and transitions after the compose, places the icons and look cells in its content step and adds the
spots (`LATE_SPOTS`). Site 19, the Drowned Galleon, is a town door in Onrac's dry dock (`water/town_onrac.py`).

All three are walked in (B6, the airship's band, CS-L100): the hike rule keeps every landing 25 steps or more from the
north's sites, and none of these adds a landing or a cell of grass.
- Site 20, the Lost Oasis: a broken sandstone gateway with two palms (2x2) on the dune sand south-east of the caravan
  camp; its door the icon's bottom-left cell, the arrival west of it on the sand, a boulder south of the door.
- Site 21, the Hidden Lagoon: a cleft in the sea cliff (2x2) on the forest shore east of Onrac, the inlet's water
  under it; its door the icon's bottom-left cell, the arrival west of it in the forest (on foot along the coast, Q15).
- Site 26, Hrimfell: an old cairn with a giant's spear (2x2) at the snowfield's south edge above the taiga valley; its
  door the icon's bottom-right cell, the arrival east of it on the snow, a snowbound boulder south of the door.
"""
from __future__ import annotations

ENTRANCES = {"wat_oasis": (27, 48), "wat_lagoon": (74, 51), "wat_hrimfell": (70, 18)}
TRANSITIONS = [
    {"x": 28, "y": 48, "targetMap": "wat-lost-oasis", "targetEntrance": "arrival"},
    {"x": 75, "y": 51, "targetMap": "wat-lagoon", "targetEntrance": "arrival"},
    {"x": 69, "y": 18, "targetMap": "wat-hrimfell-approach", "targetEntrance": "arrival"},
]
OASIS, CLEFT, CAIRN = (28, 47), (75, 50), (68, 17)


def cs6(piece: str, w: int, h: int) -> list[list[str]]:
    """The parts grid of a CS-6 pack piece (gen/approved/town/cs6_sites)."""
    return [[f"cs6_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]


OBJECTS = [
    {"type": "deco", "name": "cs20_oasis_ruin", "parts": cs6("oasis_ruin", 2, 2), "x": OASIS[0], "y": OASIS[1],
     "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[0, 1]]},
    {"type": "deco", "name": "cs21_lagoon_cleft", "parts": cs6("lagoon_cleft", 2, 2), "x": CLEFT[0], "y": CLEFT[1],
     "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[0, 1]]},
    {"type": "deco", "name": "cs26_hrimfell_cairn", "parts": cs6("hrimfell_cairn", 2, 2), "x": CAIRN[0], "y": CAIRN[1],
     "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[1, 1]]},
    # every door a doorway with one open side, its arrival (overworldLayout OW-2)
    {"type": "deco", "name": "cs20_door_south", "parts": [["boulder"]], "x": OASIS[0], "y": OASIS[1] + 2,
     "collide": "alpha"},
    {"type": "deco", "name": "cs26_door_south", "parts": [["boulder"]], "x": CAIRN[0] + 1, "y": CAIRN[1] + 2,
     "collide": "alpha", "style": "snow"},
]
# the clues beside each door (sites.yaml `clues`, lesson L5)
INSPECT = [
    {"x": OASIS[0] + 1, "y": OASIS[1] + 1, "text": [
        "A sandstone gateway half under the dunes, two palms leaning over a little pool.",
        "The caravan's drivers say a whole city sleeps under the sand here."]},
    {"x": CLEFT[0] + 1, "y": CLEFT[1] + 1, "text": [
        "A cleft splits the sea cliff. Far inside, water glints, and the surf sounds twice as loud.",
        "A tide post stands at its mouth, striped where the sea comes and goes."]},
    {"x": CAIRN[0], "y": CAIRN[1] + 1, "text": [
        "An old cairn, a giant's broken spear thrust beside it. A line of smaller cairns runs north into the white.",
        "Walk cairn to cairn, the waymarks say. Leave the line and the snow takes you back."]},
]
LATE_SPOTS = {"wat_s_oasis": ENTRANCES["wat_oasis"], "wat_s_lagoon": ENTRANCES["wat_lagoon"],
              "wat_s_hrimfell": ENTRANCES["wat_hrimfell"]}
# what each icon stands on in the composed source (a check, not a write)
GROUND = {OASIS: "st", CLEFT: "f", CAIRN: "n"}


def entrances() -> dict[str, list[int]]:
    return {e: list(c) for e, c in ENTRANCES.items()}


def transitions() -> list[dict]:
    return [dict(t) for t in TRANSITIONS]


def content(g) -> dict:
    """The doors' objects and look cells; every door and arrival is checked walkable, each icon on its ground."""
    errors = [f"site door {e} at {c} is {g[c[1], c[0]]!r}" for e, c in ENTRANCES.items() if g[c[1], c[0]] in "omWr≈"]
    errors += [f"site door at {(t['x'], t['y'])} is {g[t['y'], t['x']]!r}" for t in TRANSITIONS
               if g[t["y"], t["x"]] in "omWr≈"]
    for o in OBJECTS[:3]:
        want = GROUND[(o["x"], o["y"])]
        errors += [f"the WATER site icon {o['name']} at {(o['x'] + i, o['y'] + j)} is on {g[o['y'] + j, o['x'] + i]!r}"
                   for j, row in enumerate(o["parts"]) for i, _ in enumerate(row)
                   if [j, i][::-1] not in o["walk_cells"] and g[o["y"] + j, o["x"] + i] not in want]
    return {"objects": [dict(o) for o in OBJECTS], "inspect": [dict(i) for i in INSPECT], "errors": errors}


def patches() -> list[dict]:
    return []


def ambient() -> list[dict]:
    return []
