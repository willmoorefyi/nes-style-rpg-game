"""CS-6 (docs/CLASSIC_SITES_PLAN.md 9.7, lesson L10): the WATER sites' place types on their matched texture sets (the
user's ChatGPT renders of 2026-12-09, cut by `gen/cs2_tex_cut.py --pack cs6` into `gen/approved/town/cs6_textures`,
materials `cs6t_<place>_<piece>`). `site_floor.PLACES` takes them; `site_places.json` lists what each may use.

The ground chars of a CS-6 site script: `-` (floor_stone) the set's floor, `_` (floor) its ground 2, `+` (carpet)
the floor shaded, `%` (rubble) the floor (E7 lays the set's rubble decals), `W` / `F` the ceiling / face, `≈` water
the set's water: the galleon's flooded holds, the oasis pool, the tomb's sifting sand, the lagoon's sea, the coral
shrine's blue pools, the snowfield's frozen tarn (thin ice: no footing) and the hall-fort's ice-sheeted pits. Ground 2
is the galleon's tarred gangway, the oasis's paved court, the tombs' painted flags, the lagoon's wet tide sand (the
flats the tide covers), the shrine's pearl path, the snowfield's trodden track and the fort's plank floor. The
grottos under the lagoon take the CS-2 sea cave; the galleon's ceiling (the deck above) is shaded to 0.6 as the keel's.
"""
from __future__ import annotations


def _set(place: str, carpet: float = 0.8, ceiling: float = 1.0) -> dict:
    return {"floor_stone": {"from": f"cs6t_{place}_floor"}, "floor": {"from": f"cs6t_{place}_ground2"},
            "carpet": {"from": f"cs6t_{place}_floor", "shade": carpet}, "rubble": {"from": f"cs6t_{place}_floor"},
            "in_wall_top": {"from": f"cs6t_{place}_ceiling", **({"shade": ceiling} if ceiling != 1.0 else {})},
            "in_wall_face": {"from": f"cs6t_{place}_face"}, "water": {"from": f"cs6t_{place}_water"}}


PLACES_CS6 = {"galleon": _set("galleon", ceiling=0.6),  # site 19: a warship's decks wedged in a drowned sea cave
              "oasis": _set("oasis"),                    # site 20: the sand-buried city round its palm pool
              "sandtomb": _set("sandtomb"),              # site 20: the tombs under the city, painted sandstone
              "lagoon": _set("lagoon"),                  # site 21: the lagoon inside the cliffs, its tide flats
              "coral": _set("coral"),                    # site 21: the sahagin's coral shrine
              "snowfield": _set("snowfield"),            # site 26: the whiteout snowfield of cairns
              "hrimfell": _set("hrimfell")}              # site 26: the frost giants' hall-fort and the jarl's barrow
