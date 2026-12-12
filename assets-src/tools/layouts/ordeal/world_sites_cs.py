"""The ORDEAL region's Classic site doors on the world map (docs/CLASSIC_SITES_PLAN.md 7.1 ORDEAL, 7.2; pass CS-5;
the self-approved design sheets ~/temp/ff-game/cs5/design/site_16.md .. site_18.md, under the user's 2026-12-09
ruling). World cells throughout, pinned by hand on the composed ground as the other regions' are (CS-L38, CS-L56).
`world.py` adds the entrances and transitions after the compose, places the icons and look cells in its content step
and adds the spots (`LATE_SPOTS`) and the landings (`LATE_LANDINGS`, CS-5).

- Site 16, the Stormspire: a ruined storm-callers' spire (2x3) on a sea stack alone in the north sea, north-east of
  Cardia's north islet. The stack is new land (the user's ruling 2026-12-09: an `IsleField` in
  `world_specs/ordeal.py`, `STORM`, at least 4 cells from the seam); this module stamps it: rock under the icon and
  beside the door (its only way out is south), a grass meadow on the stack's south half, where the airship lands
  (`ord_s_stormspire_airship`). Its door the icon's bottom-left cell.
- Site 17, the Roc's Eyrie: a cave mouth with a nest spilling over its lip (2x2) on the end of the spine's west arm,
  over the heath's west edge; its door the icon's bottom-right cell, a boulder east of it (the look cell: the staff
  in the scree); the airship lands on the Citadel's hike meadow three steps south-east (`ord_s_eyrie_airship` =
  `ord_s_citadel_airship`). CS-L360 (playtest 2026-12-12): moved from beside the Citadel's gate (113, 38), 11 steps
  from it, so the Citadel can be a hike (no landing within K 25 of it, `world_specs/ordeal.py`); two taiga cells
  under the icon's top row are stamped rock (EYRIE_ROCK), the spine's arm one cell longer. No mask is written.
- Site 18, the Hermit's Hut: the hermit's own hut (pass CD's `hermit_hut`, unchanged art and size) gets a door, its
  bottom-left cell (the user's ruling 2026-12-09 overrides Cardia's R1 for the hut only, CS-L73); his slate stays on
  the bottom-right cell; a driftwood heap west of the door.
"""
from __future__ import annotations

ENTRANCES = {"ord_stormspire": (156, 32), "ord_eyrie": (108, 51), "ord_hermit": (152, 56)}
TRANSITIONS = [
    {"x": 156, "y": 31, "targetMap": "ord-stormspire-1", "targetEntrance": "arrival"},
    {"x": 108, "y": 50, "targetMap": "ord-roc-eyrie-b1", "targetEntrance": "arrival"},
    {"x": 152, "y": 55, "targetMap": "ord-hermit-hut", "targetEntrance": "arrival"},
]
SPIRE, EYRIE, HUT = (156, 29), (107, 49), (152, 54)
EYRIE_ROCK = [(107, 49), (108, 49)]           # CS-L360: the icon's top row on rock (was taiga)
# the stack's stamps: rock under the spire (not its door) and west of the door; the meadow (land cells only)
SPIRE_ROCK = [(SPIRE[0] + i, SPIRE[1] + j) for j in range(3) for i in range(2) if (i, j) != (0, 2)] + [(155, 31)]
MEADOW = [(x, y) for y in range(32, 36) for x in range(154, 162)]


def cs5(piece: str, w: int, h: int) -> list[list[str]]:
    """The parts grid of a CS-5 pack piece (gen/approved/town/cs5_sites)."""
    return [[f"cs5_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]


OBJECTS = [
    {"type": "deco", "name": "cs16_stormspire", "parts": cs5("stormspire", 2, 3), "x": SPIRE[0], "y": SPIRE[1],
     "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[0, 2]]},
    {"type": "deco", "name": "cs17_roc_eyrie", "parts": cs5("roc_eyrie", 2, 2), "x": EYRIE[0], "y": EYRIE[1],
     "collide": "alpha", "walk_cells": [[1, 1]]},
    # every door a doorway with one open side, its arrival (overworldLayout OW-2)
    {"type": "deco", "name": "cs17_door_east", "parts": [["boulder"]], "x": EYRIE[0] + 2, "y": EYRIE[1] + 1,
     "collide": "alpha"},
    {"type": "deco", "name": "cs18_door_west", "parts": [["boulder"]], "x": HUT[0] - 1, "y": HUT[1] + 1,
     "collide": "alpha"},
]
INSPECT = [
    {"x": SPIRE[0] + 1, "y": SPIRE[1] + 2, "text": [
        "A spire of salt-crusted stone stands on the sea stack. The wind howls through its louvres.",
        "Carved over the door: a curl of wind, a shut window and a little figure standing still."]},
    {"x": EYRIE[0] + 2, "y": EYRIE[1] + 1, "text": [       # CS-L360: on the door's boulder (the icon's foot is rock)
        "High in the rock a cave mouth gapes, a nest of whole trees spilling over its lip.",
        "A staff with a bird's skull is driven into the scree: a foot on sticks, and a falling man."]},
]
LATE_SPOTS = {"ord_s_stormspire": ENTRANCES["ord_stormspire"], "ord_s_eyrie": ENTRANCES["ord_eyrie"],
              "ord_s_hermit": ENTRANCES["ord_hermit"]}
LATE_LANDINGS = {"ord_s_stormspire_airship": (158, 33), "ord_s_eyrie_airship": (110, 52),
                 "ord_s_hermit_airship": (151, 57)}      # the islet's own grass, south-west of the hut
GROUND = {SPIRE: "m", EYRIE: "m"}


def entrances() -> dict[str, list[int]]:
    return {e: list(c) for e, c in ENTRANCES.items()}


def transitions() -> list[dict]:
    return [dict(t) for t in TRANSITIONS]


def _stamp(g) -> list[str]:
    """The stack's rock and meadow (ORDEAL land only; a stamp never makes land)."""
    errors = []
    for x, y in SPIRE_ROCK + MEADOW:
        if g[y, x] == "o":
            if (x, y) in SPIRE_ROCK:
                errors.append(f"ordeal: the Stormspire's rock at {(x, y)} is sea")
            continue
        g[y, x] = "m" if (x, y) in SPIRE_ROCK else "."
    g[SPIRE[1] + 2, SPIRE[0]] = "."                  # the door
    for x, y in EYRIE_ROCK:                          # CS-L360: the Eyrie's icon on the spine's arm
        if g[y, x] == "o":
            errors.append(f"ordeal: the Eyrie's rock at {(x, y)} is sea")
        else:
            g[y, x] = "m"
    return errors


def content(g) -> dict:
    """The doors' objects and look cells (after the stack's stamp); every door and arrival is checked walkable, each
    icon on its ground, each landing on grass."""
    errors = _stamp(g)
    errors += [f"site door {e} at {c} is {g[c[1], c[0]]!r}" for e, c in ENTRANCES.items() if g[c[1], c[0]] in "omWr≈"]
    errors += [f"site door at {(t['x'], t['y'])} is {g[t['y'], t['x']]!r}" for t in TRANSITIONS
               if g[t["y"], t["x"]] in "omWr≈"]
    errors += [f"landing {k} at {c} is {g[c[1], c[0]]!r}, not grass" for k, c in LATE_LANDINGS.items() if g[c[1], c[0]] != "."]
    for o in OBJECTS[:2]:
        want = GROUND[(o["x"], o["y"])]
        errors += [f"the ORDEAL site icon {o['name']} at {(o['x'] + i, o['y'] + j)} is on {g[o['y'] + j, o['x'] + i]!r}"
                   for j, row in enumerate(o["parts"]) for i, _ in enumerate(row)
                   if [i, j] not in o["walk_cells"] and g[o["y"] + j, o["x"] + i] not in want]
    return {"objects": [dict(o) for o in OBJECTS], "inspect": [dict(i) for i in INSPECT], "errors": errors}


def patches() -> list[dict]:
    return []


def ambient() -> list[dict]:
    return []
