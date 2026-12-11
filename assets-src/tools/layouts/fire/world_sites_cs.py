"""The FIRE region's Classic site doors on the world map (docs/CLASSIC_SITES_PLAN.md 7.1 FIRE, 7.2; pass CS-4; the
self-approved design sheets ~/temp/ff-game/cs4/design/site_12.md .. site_15.md, under the user's 2026-12-09 ruling).
World cells throughout, pinned by hand on the composed ground as Elfland's and the EARTH region's are
(`elf/world_sites_cs.py`, CS-L38; `earth/world_sites_cs.py`, CS-L56): no ground is written in any mask (rule 7.2-4),
so `walls`, `barriers` and `ranges` print the same cuts. `world.py` adds the entrances and transitions after the
compose, places the icons and look cells in its content step and adds the spots (`LATE_SPOTS`).

All four doors are canoe country (band B5, CS-L64): the canoe is FIRE's S14 grant, and every door stands where only a
canoe brings a party from Crescent or a dock.
- Site 12, the Sand-Keel: a buried sky-ship's stern (3x2) on the sand east of the airship's hull in the desert; its
  door the icon's bottom-right cell (the stern hatch), the arrival south of it; a boulder east of the hatch (the
  icon stands west of the dune pocket by the cinder lake's south tip, so the pocket keeps its way out).
- Site 13, the Mistwood: a fog-hung gap between two old trees (2x2) in the river forest south-west of the volcano; its
  door the icon's bottom-left cell, a copse west of it.
- Site 14, the Ember Shrine: a basalt doorway with a flame lintel (2x2) on the Cinder Wall's inner face across the
  cinder lake from the volcano; its door the icon's bottom-left cell on the shore sand, the lake west of it.
- Site 15, the Frost Shrine: an ice portal (2x2) in a snowfield on the Frost Shore's east lobe, beyond the meltwater
  stream R-frost (`world_specs/fire.py`), so a party off the `fir_ice` dock sees it across the water and needs the
  canoe; its door the icon's bottom-right cell with the sea south of it, the arrival on the taiga east of it (CS-L173,
  round 4: "way too close to the ice cavern"; it stood on the Rime Tarn's shore beside the cavern, CS-L65 / CS-L72).
"""
from __future__ import annotations

ENTRANCES = {"fir_sandkeel": (219, 232), "fir_mistwood": (179, 219), "fir_ember": (201, 202),
             "fir_frost": (245, 118)}
TRANSITIONS = [
    {"x": 219, "y": 231, "targetMap": "fir-sand-keel-1", "targetEntrance": "arrival"},
    {"x": 179, "y": 218, "targetMap": "fir-mistwood", "targetEntrance": "arrival"},
    {"x": 201, "y": 201, "targetMap": "fir-ember-shrine-b1", "targetEntrance": "arrival"},
    {"x": 244, "y": 118, "targetMap": "fir-frost-shrine-b1", "targetEntrance": "arrival"},
]
KEEL, GAP, EMBER, FROST = (217, 230), (179, 217), (201, 200), (243, 117)


def cs4(piece: str, w: int, h: int) -> list[list[str]]:
    """The parts grid of a CS-4 pack piece (gen/approved/town/cs4_sites)."""
    return [[f"cs4_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]


OBJECTS = [
    {"type": "deco", "name": "cs12_sand_keel", "parts": cs4("sand_keel", 3, 2), "x": KEEL[0], "y": KEEL[1],
     "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[2, 1]]},   # its thin top corner over the hatch blocks (OW-2)
    {"type": "deco", "name": "cs13_mistwood_gap", "parts": cs4("mistwood_gap", 2, 2), "x": GAP[0], "y": GAP[1],
     "collide": "alpha", "walk_cells": [[0, 1]]},
    {"type": "deco", "name": "cs14_ember_shrine", "parts": cs4("ember_shrine", 2, 2), "x": EMBER[0], "y": EMBER[1],
     "collide": "alpha", "walk_cells": [[0, 1]]},
    {"type": "deco", "name": "cs15_frost_shrine", "parts": cs4("frost_shrine", 2, 2), "x": FROST[0], "y": FROST[1],
     "collide": "alpha", "walk_cells": [[1, 1]]},
    # every door a doorway with one open side, its arrival (overworldLayout OW-2)
    {"type": "deco", "name": "cs12_door_east", "parts": [["boulder"]], "x": KEEL[0] + 3, "y": KEEL[1] + 1,
     "collide": "alpha"},
    {"type": "deco", "name": "cs13_door_west", "parts": [["tree_clump"]], "x": GAP[0] - 1, "y": GAP[1] + 1},
]
# the clues beside each door (sites.yaml `clues`, lesson L5)
INSPECT = [
    {"x": KEEL[0] + 1, "y": KEEL[1] + 1, "text": [
        "A ship's stern stands out of the sand, its gilded windows dark.",
        "A hatch hangs open under the stern rail. Sand hisses somewhere inside."]},
    {"x": GAP[0] + 1, "y": GAP[1] + 1, "text": [
        "Mist pours between two old trees and does not drift.",
        "A post by the path is carved with a stump, a stone, a willow and a heap of bones."]},
    {"x": EMBER[0] + 1, "y": EMBER[1] + 2, "text": [
        "A doorway cut in the basalt, a flame carved on its lintel. Warm air breathes out of it."]},
    {"x": FROST[0] + 1, "y": FROST[1], "text": [
        "An ice portal stands in a snowfield beyond the meltwater stream. Rime-white posts stand either side."]},
]
LATE_SPOTS = {"fir_s_sandkeel": ENTRANCES["fir_sandkeel"], "fir_s_mistwood": ENTRANCES["fir_mistwood"],
              "fir_s_ember": ENTRANCES["fir_ember"], "fir_s_frost": ENTRANCES["fir_frost"]}
# what each icon stands on in the composed source (a check, not a write)
GROUND = {KEEL: "s", GAP: "f", EMBER: "sm", FROST: "n"}


def entrances() -> dict[str, list[int]]:
    return {e: list(c) for e, c in ENTRANCES.items()}


def transitions() -> list[dict]:
    return [dict(t) for t in TRANSITIONS]


def content(g) -> dict:
    """The doors' objects and look cells; every door and arrival is checked walkable, each icon on its ground."""
    errors = [f"site door {e} at {c} is {g[c[1], c[0]]!r}" for e, c in ENTRANCES.items() if g[c[1], c[0]] in "omWr≈"]
    errors += [f"site door at {(t['x'], t['y'])} is {g[t['y'], t['x']]!r}" for t in TRANSITIONS
               if g[t["y"], t["x"]] in "omWr≈"]
    for o in OBJECTS[:4]:
        want = GROUND[(o["x"], o["y"])]
        errors += [f"the FIRE site icon {o['name']} at {(o['x'] + i, o['y'] + j)} is on {g[o['y'] + j, o['x'] + i]!r}"
                   for j, row in enumerate(o["parts"]) for i, _ in enumerate(row)
                   if [j, i][::-1] not in o["walk_cells"] and g[o["y"] + j, o["x"] + i] not in want]
    return {"objects": [dict(o) for o in OBJECTS], "inspect": [dict(i) for i in INSPECT], "errors": errors}


def patches() -> list[dict]:
    return []


def ambient() -> list[dict]:
    return []
