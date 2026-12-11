"""CS-4 (docs/CLASSIC_SITES_PLAN.md 9.5, lesson L10): the FIRE sites' place types on their matched texture sets (the
user's ChatGPT renders of 2026-12-09, cut by `gen/cs2_tex_cut.py --pack cs4` into `gen/approved/town/cs4_textures`,
materials `cs4t_<place>_<piece>`). `site_floor.PLACES` takes them; `site_places.json` lists what each may use.

The ground chars of a CS-4 site script: `-` (floor_stone) the set's floor, `_` (floor) its ground 2, `+` (carpet)
the floor shaded, `%` (rubble) the floor (E7 lays the set's rubble decals), `W` / `F` the ceiling / face, `≈` water
the set's water: the keel's choked sandflow, the mistwood's black pools, the glen's koi pond, the ember shrine's
running lava, the frost shrine's black meltwater. Ground 2 is the keel's sanded deck, the mistwood's path, the glen's
flagged walk, the ember shrine's cooled crust and the frost shrine's glare ice (with `MapData.slick`). The keel's ceiling (the deck above, planks and beams like its
floor) is shaded to 0.6 so the rooms read against it.
"""
from __future__ import annotations


def _set(place: str, carpet: float = 0.8, ceiling: float = 1.0) -> dict:
    return {"floor_stone": {"from": f"cs4t_{place}_floor"}, "floor": {"from": f"cs4t_{place}_ground2"},
            "carpet": {"from": f"cs4t_{place}_floor", "shade": carpet}, "rubble": {"from": f"cs4t_{place}_floor"},
            "in_wall_top": {"from": f"cs4t_{place}_ceiling", **({"shade": ceiling} if ceiling != 1.0 else {})}, "in_wall_face": {"from": f"cs4t_{place}_face"},
            "water": {"from": f"cs4t_{place}_water"}}


PLACES_CS4 = {"keel": _set("keel", ceiling=0.6),  # site 12, the Sand-Keel: a buried sky-ship's decks and holds
              "mistwood": _set("mistwood"),       # site 13, the Mistwood: fog forest, mossy path, black pools
              "glen": _set("glen"),               # site 13, the Shadow Glen: the ninja village's bamboo and flags
              "glen_home": _set("glen_home"),     # site 13, round 4 (CS-L175): the glen's homes, cedar and tatami
              "ember": _set("ember"),             # site 14, the Ember Shrine: basalt, cinder flags, lava channels
              "frost": _set("frost")}             # site 15, the Frost Shrine: glacier ice, snow flags, glare ice
