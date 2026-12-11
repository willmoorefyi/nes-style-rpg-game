"""The Frost Shrine B2, the Altar of Winter (docs/CLASSIC_SITES_PLAN.md 7.1 site 15, cs15; band B5) ->
assets-src/maps/fir-frost-shrine-b2.yaml.

  python3 -I assets-src/tools/layouts/fire/frost_b2.py && python3 -I assets-src/tools/build_map.py fir-frost-shrine-b2

The stair from B1 comes down at the stair foot (design sheet ~/temp/ff-game/cs4/design/site_15.md 4). The cross field
above it has two snow islands, a chest on one, and a fence of posts over the snow; its east gap leads to the frozen colonnade, walked; the colonnade's
north door opens on the altar field, whose posts bring a careful party to the foot of the dais's one gap. The Rime
Wyrm coils in it: a slide stops in front of it and the party steps up by hand. The altar of winter stands on the
dais, the boss chest behind it.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import FROST_2, OUT, SiteFloor, chest, cs4, table_lines  # noqa: E402
from frost_common import field  # noqa: E402

N, BAND = 15, "B5"
NOTE = ("Concept: the glacier shrine's lower hall, where the frost-keepers held the north's winter spirit on its altar; "
        "a white wyrm of the high ice has coiled round it.\n"
        "Distinct: a cross field of glare ice and snow islands; a colonnade of ice pillars; the altar field's posts; "
        "the dais of the winter altar above its one gap.\n"
        "Topology: the stair foot -> the cross field (four islands, a chest) -> the colonnade (a chest) -> the altar "
        "field -> the dais's gap (the Rime Wyrm) -> the dais (the altar, the boss chest).")
W, H = 44, 40
# round 4 (CS-L174): the east gap is no longer one slide up the field's edge; a fence of three posts closes the east
# columns over the snow, and the way is five slides (up to the west island, east to the post, down, east, up)
CROSS = ["##############",
         "#~~~~~~~~~~~~#",
         "#~~~~~~o~~~~~#",
         "#~~~~~~~~~o~~#",
         "#~~~~~~~~~IC~#",
         "#~~~~~~~~~~~~#",
         "#~~~~~~~~~~~o#",
         "#~~I~~~~~~~o~X",
         "#~~~~~~~~o~~~#",
         "#o~~~~~~~~ooo#",
         "#............#",
         "####E#########"]
ALTAR = ["##########B#####",
         "#~~~~~~~~o~~~~~#",
         "#~~~~~~~~~~~~o~#",
         "#~~~~~~~~~~~~~~#",
         "#~~o~~~~~~~~~~~#",
         "#~~~~~~~~~~~~~~#",
         "#~~~~~~~o~~~~~~#",
         "#~~~~~~~~~~~~~o#",
         "#.........b....#",
         "#######E########"]


def build() -> tuple[SiteFloor, list]:
    f = SiteFloor(N, "fir-frost-shrine-b2", "The Frost Shrine B2", W, H, script="fire/frost_b2.py", place="frost",
                  exit_to=(OUT, "fir_frost"))
    g = f.g
    slick: list = []
    g.carve(3, 32, 12, 36, "-")                                # the stair foot
    g.carve(7, 30, 7, 31, "-")                                 # up to the cross field
    g.carve(17, 25, 19, 25, "-")                               # the cross field's east gap to the colonnade
    g.carve(20, 25, 40, 29, "-")                               # the frozen colonnade
    g.carve(31, 22, 31, 24, "-")                               # up to the altar field
    g.carve(34, 9, 34, 11, "-")                                # the dais's gap, above the Wyrm
    g.carve(28, 3, 40, 8, "-")                                 # the dais
    cross = field(f, 3, 18, CROSS, slick)
    altar = field(f, 24, 12, ALTAR, slick)
    g.faces(2)
    f.stairs_up(4, 30, "fir-frost-shrine-b1", "from_b2")
    (bx, by), = altar["B"]
    f.boss(bx, by - 1, ["rime_wyrm", "winter_wolf", "winter_wolf"], "The Rime Wyrm uncoils from the altar's gap, rime falling!")
    f.look(bx + 1, by, "Frost-white scales as big as shields lie in the gap.", "The cold here bites through boots.")
    # the stair foot and the colonnade
    f.deco(cs4("crampon_rack", 1, 2), 9, 30, on_wall=True)
    f.deco(cs4("frozen_pilgrim", 1, 2), 11, 32)
    f.look(11, 33, "Another pilgrim, frozen kneeling. His crampons are still in his hand.",
           "Scratched in the ice by him: \"THE GAP IS GUARDED.\"")
    for x in (22, 26, 30, 34, 38):
        f.deco(cs4("ice_pillar", 1, 2), x, 25)
    f.deco(cs4("icicle_curtain", 2, 1), 24, 23, on_wall=True)
    f.deco(cs4("keepers_tablet", 1, 2), 36, 23, on_wall=True)
    f.look(36, 24, "A keepers' tablet: \"THE WINTER SPIRIT SLEEPS ON THE ALTAR.\"",
           "\"ONE GAP TO THE DAIS. WALK THE POSTS TO IT.\"")
    # the dais
    f.deco(cs4("winter_altar", 3, 2), 33, 3)
    f.look(34, 5, "The altar of winter. Frost grows on it in feathers as you watch.",
           "Something inside the ice is asleep.")
    f.deco(cs4("frozen_brazier", 1, 2), 29, 3)
    f.deco(cs4("frozen_brazier", 1, 2), 39, 3)
    (cx, cy), = cross["C"]
    f.npcs += [chest(N, BAND, "stair_foot", 3, 36), chest(N, BAND, "cross_island", cx, cy),
               chest(N, BAND, "colonnade", 40, 29, last=True), chest(N, BAND, "altar", 38, 7, boss=True)]
    return f, slick


def main() -> None:
    f, slick = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [4, 32], "cs15_anchor_summoner": [34, 6]}
    print(f.write_floor("The Frost Shrine B2: the cross field, the colonnade and the altar of winter.\n" + NOTE, ents,
                        table=FROST_2, roots=["cs15_anchor_summoner"], backdrop="ice_cave", extra={"slick": slick}))


if __name__ == "__main__":
    main()
