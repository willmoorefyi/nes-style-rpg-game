"""CS-3 (docs/CLASSIC_SITES_PLAN.md 9.4, lesson L10): the EARTH sites' place types on their matched texture sets (the
user's ChatGPT renders of 2026-12-08, cut by `gen/cs2_tex_cut.py --pack cs3` into `gen/approved/town/cs3_textures`,
materials `cs3t_<place>_<piece>`). `site_floor.PLACES` takes them; `site_places.json` lists what each may use.

The ground chars of a CS-3 site script: `-` (floor_stone) the set's floor, `_` (floor) its ground 2, `+` (carpet)
the floor shaded, `%` (rubble) the floor (E7 lays the set's rubble decals), `W` / `F` the ceiling / face, `≈` water
the set's water (the mine has none), and in the fen `=` the boardwalk (`bridge_h`, and `bridge_v`, the deck turned a
quarter for a north-south run).
"""
from __future__ import annotations


def _set(place: str, water: bool = True, carpet: float = 0.8) -> dict:
    m = {"floor_stone": {"from": f"cs3t_{place}_floor"}, "floor": {"from": f"cs3t_{place}_ground2"},
         "carpet": {"from": f"cs3t_{place}_floor", "shade": carpet}, "rubble": {"from": f"cs3t_{place}_floor"},
         "in_wall_top": {"from": f"cs3t_{place}_ceiling"}, "in_wall_face": {"from": f"cs3t_{place}_face"}}
    if water:
        m["water"] = {"from": f"cs3t_{place}_water"}
    return m


MINE = _set("mine", water=False)                  # site 9, the Duergar Deepmine: timbered rock, gravel, the haulage way
MILLRACE = _set("millrace")                       # site 28, Nerrick's Millrace: dwarf ashlar, flags, the drained bed
UNDERCROFT = _set("undercroft")                   # site 10, the Melmond Undercroft: brick, cracked flags, rot crust
FEN = {**_set("fen"), "bridge_h": {"from": "cs3t_fen_bridge"}, "bridge_v": {"from": "cs3t_fen_bridge_v"}}   # site 11
SUNKEN_TEMPLE = _set("sunken_temple")             # site 11's temple: carved lizard reliefs, sunken and silted flags

PLACES_CS3 = {"mine": MINE, "millrace": MILLRACE, "undercroft": UNDERCROFT, "fen": FEN, "sunken_temple": SUNKEN_TEMPLE}
