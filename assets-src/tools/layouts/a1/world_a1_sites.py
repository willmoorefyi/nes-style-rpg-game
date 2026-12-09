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
- Site 4, Howling Hollow: a den mouth in the copse by the tarn north of the sound (CS-2 fix2: further from Cornelia
  than the Temple of Fiends; it was in the forest west of Cornelia's west road).
"""
from __future__ import annotations

from worldgen import spec as S

# the doors: entrance (the arrival when the party leaves the site) and transition cells, rel
ENTRANCES = {"a1_crypt": (22, -3), "a1_lighthouse": (54, -1), "a1_cove": (54, 9), "a1_hollow": (44, -34)}
TRANSITIONS = [
    {"x": 23, "y": -3, "targetMap": "a1-erdrick-crypt-b1", "targetEntrance": "arrival"},
    {"x": 54, "y": -2, "targetMap": "a1-lighthouse-1f", "targetEntrance": "arrival"},
    {"x": 54, "y": 8, "targetMap": "a1-cove-b1", "targetEntrance": "islet"},
    {"x": 44, "y": -35, "targetMap": "a1-howling-hollow", "targetEntrance": "arrival"},
]
# the art: the user's CS-1 pack (gen/approved/town/cs1_sites, gen/cs1_art_cut.py); `art` names a piece's parts grid
# (CS art, 2026-12-08: the crypt stair and the beacon tower pair are the cs_art_fix renders, in the CS-2 sheet `cs2`)
def art(piece: str, w: int, h: int, pack: str = "cs1") -> list[list[str]]:
    return [[f"{pack}_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]



OBJECTS = [
    # one cell between the tomb's road end and its east flowers (the clearing has no free 2x2)
    {"type": "deco", "name": "cs01_crypt_stair", "parts": art("crypt_stair", 1, 1, "cs2"), "x": 23, "y": -3, "walk_cells": [[0, 0]]},
    # the squat signal tower, 2x3 since the user's ruling of 2026-12-08 (the lighthouse's footprint; CS art made it 1x2,
    # far too small): the brazier on the top row, the door its bottom-left cell [0, 2] on the world door (200, 153) as
    # before; every other cell blocks (collide: alpha, as the lighthouse)
    {"type": "deco", "name": "cs03_beacon_tower", "parts": art("beacon_tower", 2, 3, "cs2"), "x": 54, "y": -4,
     "walk_cells": [[0, 2]], "collide": "alpha"},
    {"type": "deco", "name": "cs03_cove_mouth", "parts": art("cove_cave_mouth", 2, 2), "x": 54, "y": 7, "offset": [-24, 0],
     "walk_cells": [[0, 1]]},
    # CS-2 fix2 (item 1): the den in the copse by the tarn north of the sound, 82 steps from Cornelia (the temple is 67;
    # it was 18, in the forest west of Cornelia's west road)
    {"type": "deco", "name": "cs04_hollow_mouth", "parts": art("den_mouth", 2, 2), "x": 44, "y": -36, "offset": [-24, 0],
     "walk_cells": [[0, 1]]},
    # the two doors on the shore and the islet keep one way in (the warp_leaves rule of the chunks they share with FIRE)
    # CS-1 fix: the town's clue; the sign west of the tower's door, the tower's own bottom-right cell east of it, so the
    # door keeps its one way in from the south (warp_leaves; the 1x2 tower's guard stone is gone with it)
    {"type": "deco", "name": "cs03_tower_sign", "parts": [["signpost"]], "x": 53, "y": -2},
    {"type": "deco", "name": "cs04_hollow_bush", "parts": [["bush"]], "x": 43, "y": -35},
    {"type": "deco", "name": "cs03_cove_stone", "parts": [["boulder"]], "x": 53, "y": 8, "collide": "alpha"},
]
INSPECT = [
    {"x": 53, "y": -2, "text": ["The sign reads: \"PRAVOKA LIGHT. Keep the fire, keep the fleet.\"",
                                "Scratched under it: \"When the light burns, the old road rises to the islet.\""]},
    {"x": 55, "y": -2, "text": ["A squat signal tower of tarred stone, its brazier cage black with old soot.",
                                "Pravoka's fishers say the beacon has not burned since the pirates came."]},
]
SPOTS = {"a1_s_crypt": {"at": (22, -3), "kind": "land"}, "a1_s_lighthouse": {"at": (54, -1), "kind": "land"},
         "a1_s_cove": {"at": (54, 9), "kind": "land"}, "a1_s_hollow": {"at": (44, -34), "kind": "land"}}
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


def patches() -> list[dict]:
    """The causeway patch (M13): Bridge while the beacon burns, drawn with the pack's causeway stones; and (CS-1 fix)
    the tower lit, its top row repainted with the lit render (the cage burning; the 2x3 ON frame differs from the OFF
    in the top row's two cells only, so the rows below have no patch). Both keep the walking: the causeway is the
    Bridge the verifier models, the top row stays solid (wall, as the icon blocks it)."""
    tower = next(o for o in OBJECTS if o["name"] == "cs03_beacon_tower")
    tx, ty = _w((tower["x"], tower["y"]))
    lit = {**tower, "parts": art("beacon_tower_lit", 2, 3, "cs2"), "x": tx, "y": ty}
    stones = [{"type": "deco", "parts": art("causeway_tile", 1, 1), "x": _w(c)[0], "y": _w(c)[1], "on_water": True,
               "block": False} for c in CAUSEWAY]
    # the causeway's art is the sea under the pack's stepping stones (ground `o`), its terrain Bridge (9)
    return [{"id": "a1_cs03_causeway", "flag": CAUSEWAY_FLAG, "ground": "o", "terrain": 9,
             "cells": [list(_w(c)) for c in CAUSEWAY], "objects": stones},
            {"id": "a1_cs03_beacon_lit", "flag": CAUSEWAY_FLAG, "ground": ".", "terrain": 1,
             "cells": [[tx, ty], [tx + 1, ty]], "objects": [lit]}]


def ambient() -> list[dict]:
    """CS-1 fix: the tower's beacon burns on the world map once lit, a fire glow over its roof (a prop-less flame light
    on CS03_BEACON; FieldAmbient draws it only while the flag is set)."""
    tower = next(o for o in OBJECTS if o["name"] == "cs03_beacon_tower")
    tx, ty = _w((tower["x"], tower["y"]))
    # the fire's core sits at the top row's middle, art px (45, 18) of the left cell (the 2x3 render's brazier)
    return [{"kind": "flame", "x": tx, "y": ty, "ox": 45, "oy": 18, "style": "fire", "glow": 48,
             "requiredFlag": CAUSEWAY_FLAG}]


def content(g) -> dict:
    """The sites' objects and inspect cells at their world cells; every door cell is checked walkable."""
    objs = [{**o, "x": _w((o["x"], o["y"]))[0], "y": _w((o["x"], o["y"]))[1]} for o in OBJECTS]
    insp = [{**i, "x": _w((i["x"], i["y"]))[0], "y": _w((i["x"], i["y"]))[1]} for i in INSPECT]
    errors = [f"site door {e} at {_w(c)} is {g[_w(c)[1], _w(c)[0]]!r}" for e, c in ENTRANCES.items()
              if g[_w(c)[1], _w(c)[0]] in "omWr≈"]
    return {"objects": objs, "inspect": insp, "errors": errors}
