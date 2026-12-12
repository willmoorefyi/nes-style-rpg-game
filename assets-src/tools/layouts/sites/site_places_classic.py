"""Classic pass T0 (CS-L208): the kit materials of the main-quest dungeons' place types (site_places.d/classic.json) on
their matched texture sets (the ChatGPT renders of 2026-12-11, cut by `gen/cs2_tex_cut.py --pack cl_<pack>` into
`gen/approved/town/cl_<pack>_textures`, materials `clt_<place>_<piece>`), as the Ice Cavern's (site_places_ice.py).

The ground chars: `-` (floor_stone) the floor, the set's ground 2 on its own char (`+` carpet, or `_` floor, when the
set names `_`: the other then takes the floor), `%` (rubble) the floor with the set's rubble decals (E7), `W` / `F` the
ceiling / face, and `~` the set's fifth piece where it has one: the water (marsh, shrine, waterfall), Gurgu's lava, the
Mirage's shaft void and the Sky Castle's open sky (each tranche decides its own ground for the last three).
"""
from __future__ import annotations


def _kit(place: str, g2: str, fifth: bool) -> dict:
    pre = f"clt_{place}"
    k = {"floor_stone": {"from": f"{pre}_floor"}, "rubble": {"from": f"{pre}_floor"},
         "carpet": {"from": f"{pre}_ground2" if g2 == "+" else f"{pre}_floor"},
         "floor": {"from": f"{pre}_ground2" if g2 == "_" else f"{pre}_floor"},
         "in_wall_top": {"from": f"{pre}_ceiling"}, "in_wall_face": {"from": f"{pre}_face"}}
    if fifth:
        k["water"] = {"from": f"{pre}_water"}
    return k


PLACES_CLASSIC = {
    "cave_dwelling": _kit("cave_dwelling", "+", False),
    "citadel": _kit("citadel", "+", False),
    "dragon_warren": _kit("dragon_warren", "_", False),
    "earth_cave": _kit("earth_cave", "_", False),
    "earth_deep": _kit("earth_deep", "_", False),
    "fiend_past": _kit("fiend_past", "_", False),
    "fiend_ruin": _kit("fiend_ruin", "_", False),
    "keep_ruin": _kit("keep_ruin", "+", False),
    "marsh_bog": _kit("marsh_bog", "_", True),
    "mirage": _kit("mirage", "+", True),
    "sea_shrine": _kit("sea_shrine", "+", True),
    "sky_tech": _kit("sky_tech", "+", True),
    "volcano": _kit("volcano", "_", True),
    "waterfall_cave": _kit("waterfall_cave", "+", True),
}
