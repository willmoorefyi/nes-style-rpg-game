"""Playtest fix 4 (ice-cavern, docs/CLASSIC_SITES_PLAN.md "Playtest fix 4 (ice-cavern)"): the Ice Cavern's place type
on its matched texture set (the ChatGPT render of 2026-12-11, cut by `gen/cs2_tex_cut.py --pack ice` into
`gen/approved/town/ice_textures`, materials `icet_ice_cave_<piece>`). The Ice Cavern is a main-quest dungeon, not a
Classic site, but its floors are built by `ClassicFloor` (layouts/classic/classic_floor.py, a `SiteFloor`) so they obey the same construction rules.

The ground chars: `-` (floor_stone) the rimed rock floor, `+` (carpet) the sheet ice (the set's ground 2), `_` (floor)
packed snow (the rimed floor itself: shaded light it read as a flat pale tile, so the snow is the drifts' props), `%` (rubble) the floor with the set's rubble decals (E7), `W` / `F` the ceiling
(shaded 0.72: the render's ceiling was as light as the floor, so the walls did not read) / face, `≈` the meltwater.
"""
from __future__ import annotations

PRE = "icet_ice_cave"
ICE_CAVE = {"floor_stone": {"from": f"{PRE}_floor"}, "carpet": {"from": f"{PRE}_ground2"},
            "floor": {"from": f"{PRE}_floor"}, "rubble": {"from": f"{PRE}_floor"},
            "in_wall_top": {"from": f"{PRE}_ceiling", "shade": 0.72}, "in_wall_face": {"from": f"{PRE}_face"},
            "water": {"from": f"{PRE}_water"}}
PLACES_ICE = {"ice_cave": ICE_CAVE}
