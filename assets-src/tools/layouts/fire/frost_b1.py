"""The Frost Shrine B1, the Hall of Posts (docs/CLASSIC_SITES_PLAN.md 7.1 site 15, cs15; band B5) ->
assets-src/maps/fir-frost-shrine-b1.yaml.

  python3 -I assets-src/tools/layouts/fire/frost_b1.py && python3 -I assets-src/tools/build_map.py fir-frost-shrine-b1

Sliding ice (M5; design sheet ~/temp/ff-game/cs4/design/site_15.md 3, 4): a step onto glare ice carries the party on
until a post, a bank, a wall or a stretch of snow stops it. The entry hall's stele and a frozen pilgrim give the rule;
the first field asks one post to be aimed at; the long hall's posts take three slides to the stair landing's gap in
its north wall, with a chest on its middle island; the side field, off the entry hall, has a chest on its corner
island. Every field's south row is snow, so every stop has a way back.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import FROST_1, OUT, SiteFloor, chest, cs4, table_lines  # noqa: E402
from frost_common import field  # noqa: E402

N, BAND = 15, "B5"
NOTE = ("Concept: the frost-keepers' shrine cut into the glacier of the Rime Hollow, its floors glare ice the keepers "
        "walked in iron crampons.\n"
        "Distinct: glossy blue ice against snow-dusted flags; squat stone posts and snow banks standing up from the "
        "ice; the keepers' stele; a pilgrim frozen where the ice beat him.\n"
        "Topology: the door -> the entry hall -> the first field (one post) -> the long hall (three slides; the middle "
        "island) -> the landing and the stair down; the entry hall -> the side field (the corner island).")
W, H = 48, 44
FIRST = ["####X#######",
         "#~~o~~~~~~~#",
         "#~~~~~~~~~~#",
         "#~~~~~~~~~~#",
         "#~~~~~~~~~~#",
         "#...b......#",
         "########E###"]
LONG = ["####################",
        "#~~~~~~~TTT~~~~~~~o#",
        "#~~~~~~o~o~~~~~~~~~#",
        "#~~~~~~~~~~o~~~~~~~#",
        "#~~~~~~~~~~~~~~~~~~#",
        "#~~~~MC~~~~~o~~~~~~#",
        "#~~~~MM~~~o~~~~~~~~#",
        "#~~~~~~~~~~~~~~~~~~#",
        "#~~~~~~~~~~~~~~~~~~#",
        "#~~~~~~~~~~~~~~~~~~#",
        "#..................#",
        "#########E##########"]
SIDE = ["############",
        "#~~o~~~~~TC#",
        "#~~~~~~~~TT#",
        "#~~~~~~~~o~#",
        "#o~~~~~~~~~#",
        "#~~~~~~~~~~#",
        "#~~~~~~~~~~#",
        "#..........#",
        "##E#########"]


def build() -> tuple[SiteFloor, list]:
    f = SiteFloor(N, "fir-frost-shrine-b1", "The Frost Shrine B1", W, H, script="fire/frost_b1.py", place="frost",
                  exit_to=(OUT, "fir_frost"))
    g = f.g
    slick: list = []
    g.carve(16, 37, 39, 40, "-")                               # the entry hall
    g.carve(23, 41, 24, H - 1, "-")                            # the way in from the door
    g.carve(18, 2, 26, 7, "-")                                 # the stair landing
    g.carve(21, 8, 23, 10, "-")                                # the gap from the long hall up to it
    g.carve(26, 33, 26, 36, "-")                               # the entry hall up to the first field
    g.carve(22, 21, 22, 25, "-")                               # the first field up to the long hall
    g.carve(36, 35, 36, 36, "-")                               # the entry hall up to the side field
    field(f, 18, 26, FIRST, slick)
    long_ = field(f, 13, 10, LONG, slick)
    side = field(f, 34, 26, SIDE, slick)
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "fir_frost"} for x in (23, 24)]
    # the rule (L5): the keepers' stele, the frozen pilgrim by the way up to the first field
    f.deco(cs4("keepers_stele", 1, 2), 19, 35, on_wall=True)
    f.look(19, 36, "The frost-keepers' stele: \"THE FLOOR RUNS LIKE WATER.\"",
           "\"ONLY STONE AND SNOW WILL HOLD YOU.\"")
    f.deco(cs4("frozen_pilgrim", 1, 2), 28, 37)
    f.look(28, 38, "A pilgrim, frozen standing. A note is pinned to his coat:",
           "\"I tried to cross straight. Should have aimed for the posts.\"")
    f.deco(cs4("crampon_rack", 1, 2), 33, 35, on_wall=True)
    f.look(33, 36, "A rack of iron crampons, every one rusted to its peg.", "The keepers walked the ice in these.")
    for x in (16, 39):
        f.deco(cs4("ice_pillar", 1, 2), x, 37)
    f.deco(cs4("icicle_curtain", 2, 1), 29, 35, on_wall=True)
    # the landing
    f.deco(cs4("frozen_brazier", 1, 2), 18, 2)
    f.deco(cs4("frozen_brazier", 1, 2), 26, 2)
    f.deco(cs4("icicle_curtain", 2, 1), 22, 1, on_wall=True)
    f.stairs_down(20, 3, "fir-frost-shrine-b2", "arrival")
    (cx, cy), = long_["C"]
    (sx, sy), = side["C"]
    f.npcs += [chest(N, BAND, "entry", 17, 40), chest(N, BAND, "long_island", cx, cy),
               chest(N, BAND, "side_island", sx, sy), chest(N, BAND, "landing", 25, 6)]
    return f, slick


def main() -> None:
    f, slick = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [23, 41], "from_b2": [21, 5]}
    print(f.write_floor("The Frost Shrine B1: the entry hall and the three fields of glare ice.\n" + NOTE, ents,
                        table=FROST_1, roots=["from_b2"], backdrop="ice_cave", extra={"slick": slick}))


if __name__ == "__main__":
    main()
