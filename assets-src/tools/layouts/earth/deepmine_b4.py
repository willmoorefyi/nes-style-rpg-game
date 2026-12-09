"""The Duergar Deepmine B4, the Heart (docs/CLASSIC_SITES_PLAN.md 7.1 site 9, cs09; band B4) ->
assets-src/maps/ert-deepmine-b4.yaml.

  python3 -I assets-src/tools/layouts/earth/deepmine_b4.py && python3 -I assets-src/tools/build_map.py ert-deepmine-b4

The stair from the east platform comes down into the Delver's fresh diggings, clawed tunnels that wind up both ways to
a long gallery; its one arch, dug by hands not picks, opens on the Heart, a cavern of glowing ore and raw clay where the
Deep Delver still digs (the boss on the arch) (design sheet ~/temp/ff-game/cs3/design/site_09.md 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import DEEP_B4, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from deepmine_common import N  # noqa: E402

NOTE = ("Concept: the bottom of the Deepmine, where the eldest golem was told to dig until the lode ran out and broke "
        "into the Heart, a vein of living clay; it is digging still.\n"
        "Distinct: clawed tunnels with no timber; a long gallery of the Delver's diggings; the Heart's arch, the rock not "
        "cut but dug by hands; the Heart itself, raw clay round a seam of ore that glows from inside.\n"
        "Topology: the stair from B3 -> the arrival hall -> two clawed tunnels up -> the diggings (two chests) -> the "
        "arch (the Deep Delver) -> the Heart (the boss chest, the ore seam).")
W, H = 48, 40
BOSS = (23, 13)


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-deepmine-b4", "The Deepmine B4", W, H, script="earth/deepmine_b4.py", place="mine",
                  exit_to=("overworld", "ert_deepmine"))
    g = f.g
    for r in ((18, 32, 28, 37),                                # the arrival hall
              (8, 20, 9, 34), (10, 33, 17, 34),                # the west clawed tunnel
              (37, 20, 38, 34), (29, 33, 36, 34),              # the east clawed tunnel
              (8, 15, 38, 19),                                 # the Delver's diggings
              (23, 12, 23, 14),                                # the Heart's arch
              (14, 4, 34, 11)):                                # the Heart
        g.carve(*r, "-")
    g.carve(15, 6, 33, 10, "_")                                # raw clay floor of the Heart
    for x, y in ((12, 17), (30, 18), (9, 25), (38, 28), (16, 9), (32, 7)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(22, 30, "ert-deepmine-b3", "from_b4")
    f.wall(cs3("ore_seam", 2, 1), 19, 3)
    f.look(24, 15, "The rock of the arch is not cut. It was dug by hands.", "Clay is packed in the claw marks.")
    f.boss(*BOSS, ["deep_delver", "mummy", "mummy"], "The Deep Delver turns from the Heart, still digging!")
    f.look(10, 21, "Claw marks score the tunnel walls, each furrow as wide as a pick.", "No timber holds this roof.")
    place(f, "skeleton_slumped", 35, 16)
    place(f, "bone_pile", 11, 16)
    place(f, "crystal_cluster", 15, 5)
    place(f, "crystal_cluster", 33, 9)
    f.npcs += [chest(N, "west_diggings", 8, 16), chest(N, "east_diggings", 38, 16, last=True),
               chest(N, "heart", 30, 5, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [22, 32], "cs09_anchor_summoner": [20, 5]}
    print(f.write_floor("The Deepmine B4: the Delver's diggings and the Heart.\n" + NOTE, ents, table=DEEP_B4,
                        roots=["cs09_anchor_summoner"], backdrop="abandoned_castle"))


if __name__ == "__main__":
    main()
