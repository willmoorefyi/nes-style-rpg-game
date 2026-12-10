"""CS-7 (docs/CLASSIC_SITES_PLAN.md 9.7, lesson L10): the WIND sites' place types on their matched texture sets (the
user's ChatGPT renders of 2026-12-10, cut by `gen/cs2_tex_cut.py --pack cs7` into `gen/approved/town/cs7_textures`,
materials `cs7t_<place>_<piece>`). `site_floor.PLACES` takes them; `site_places.json` lists what each may use.

The ground chars of a CS-7 site script: `-` (floor_stone) the set's floor, `_` (floor) its ground 2, `+` (carpet)
the floor shaded, `%` (rubble) the floor (E7 lays the set's rubble decals), `W` / `F` the ceiling / face, `≈` water
the set's water: the barrows' peat pools, the sky-dock's open sky (the void under the gantries), the vaults' star-well
pool, the castle's flooded crypt and the barrens' open lake water. Ground 2 is the barrows' laid flags, the dock's
plank decks, the vaults' night-blue inlay, the castle's crimson carpet and the barrens' lake ice. The ice caves under
the Barrens take the CS-4 frost set.
"""
from __future__ import annotations

from sites.site_places_cs6 import PLACES_CS6  # noqa: F401  (re-exported: site_floor's one import line)


def _set(place: str, carpet: float = 0.8, ceiling: float = 1.0) -> dict:
    return {"floor_stone": {"from": f"cs7t_{place}_floor"}, "floor": {"from": f"cs7t_{place}_ground2"},
            "carpet": {"from": f"cs7t_{place}_floor", "shade": carpet}, "rubble": {"from": f"cs7t_{place}_floor"},
            "in_wall_top": {"from": f"cs7t_{place}_ceiling", **({"shade": ceiling} if ceiling != 1.0 else {})},
            "in_wall_face": {"from": f"cs7t_{place}_face"}, "water": {"from": f"cs7t_{place}_water"}}


PLACES_CS7 = {"cairnmoor": _set("cairnmoor"),            # site 22: the peat barrows under Gaia's moors
              "windworks": _set("windworks", ceiling=0.8),  # site 23: the derelict sky-dock's gantries and decks
              "vaults": _set("vaults"),                     # site 24: the star vaults under Lufenia's observatory
              "nocturne": _set("nocturne"),                 # site 25: the ruined moon castle on the northern isle
              "barrens": _set("barrens")}                   # site 27: the tundra and the lake of the Tusk Barrens
