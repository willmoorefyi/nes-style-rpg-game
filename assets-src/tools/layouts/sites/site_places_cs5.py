"""CS-5 (docs/CLASSIC_SITES_PLAN.md 9.6, lesson L10): the ORDEAL sites' place types on their matched texture sets (the
user's ChatGPT renders of 2026-12-09, cut by `gen/cs2_tex_cut.py --pack cs5` into `gen/approved/town/cs5_textures`,
materials `cs5t_<place>_<piece>`). `site_floor.PLACES` takes them; `site_places.json` lists what each may use.

The ground chars of a CS-5 site script: `-` (floor_stone) the set's floor, `_` (floor) its ground 2, `+` (carpet) the
floor shaded, `%` (rubble) the floor (E7 lays the set's rubble decals), `W` / `F` the ceiling / face, `≈` water the
set's water. The Stormspire's ground 2 is the open ledge rock, its water the sea far below a fallen floor; the Eyrie's
ground 2 is the woven nest floor (where the cracks lie), its water a chasm. The Hermit's Hut (`hut`) is A1's house set
(driftwood boards and fieldstone), with the hut's own props.
"""
from __future__ import annotations


def _set(place: str, carpet: float = 0.8) -> dict:
    return {"floor_stone": {"from": f"cs5t_{place}_floor"}, "floor": {"from": f"cs5t_{place}_ground2"},
            "carpet": {"from": f"cs5t_{place}_floor", "shade": carpet}, "rubble": {"from": f"cs5t_{place}_floor"},
            "in_wall_top": {"from": f"cs5t_{place}_ceiling"}, "in_wall_face": {"from": f"cs5t_{place}_face"},
            "water": {"from": f"cs5t_{place}_water"}}


HUT = {"floor": {"from": "cs2t_house_floor"}, "floor_stone": {"from": "cs2t_house_ground2"},
       "in_wall_face": {"from": "cs2t_house_face"}, "in_wall_top": {"from": "cs2t_house_ceiling"},
       "rubble": {"from": "cs2t_house_floor"}, "carpet": {"from": "carpet", "shade": 0.5, "sat": 0.6}}

PLACES_CS5 = {"storm": _set("storm"),   # site 16, the Stormspire: wind-scoured halls, ledges over the sea
              "eyrie": _set("eyrie")}   # site 17, the Roc's Eyrie: mountain rock, woven nest floors, chasms
HUT_CS5 = HUT                           # site 18, the Hermit's Hut (house kits)
HOUSE_PLACES_CS5 = {"hut": HUT_CS5}       # T0 (CS-L203): site_registry gives these the house kits
