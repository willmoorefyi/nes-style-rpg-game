"""The Melmond Undercroft B1, the Cellars (docs/CLASSIC_SITES_PLAN.md 7.1 site 10, cs10; band B4) ->
assets-src/maps/ert-undercroft-b1.yaml.

  python3 -I assets-src/tools/layouts/earth/undercroft_b1.py && python3 -I assets-src/tools/build_map.py ert-undercroft-b1

The cellars under Melmond's two fallen houses (D-CS19: a hatch in each ruin, `melmond_undercroft_a` and `_b`, both into
this floor), joined by an old tunnel. In the north-east the cistern room holds font 1, dry since the spring failed; its
tap sends clean water down a gutter to the rot mist that fills the crypt stair's passage, and the mist draws back
(CS10_FONT_1). Down the stair is the plague crypt (design sheet ~/temp/ff-game/cs3/design/site_10.md 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import CROFT_B1, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from undercroft_common import N, font  # noqa: E402

NOTE = ("Concept: the cellars of the two Melmond houses that fell in the first winter of the rot, over the old plague "
        "crypt; the crypt's fonts ran dry when the spring failed, and the rot mist rose through the cellars.\n"
        "Distinct: two family cellars with their racks, casks and coal chute, and their notes left behind; the cistern "
        "room with its dry font and the gutter to the mist; the mist bank over the crypt stair; the old drain's rat nest.\n"
        "Topology: hatch A (north cellar) and hatch B (south cellar) joined by the tunnel -> the cistern room (font 1) "
        "-> the mist clears -> the crypt stair down to B2; the cooper's store and the old drain off the tunnel.")
W, H = 44, 34
MELMOND = "melmond"


def build() -> tuple[SiteFloor, list[dict]]:
    f = SiteFloor(N, "ert-undercroft-b1", "The Undercroft B1", W, H, script="earth/undercroft_b1.py", place="undercroft",
                  exit_to=(MELMOND, "melmond_undercroft_a"))
    g = f.g
    for r in ((5, 4, 14, 8),                                   # the north cellar (hatch A)
              (15, 6, 28, 7), (29, 4, 38, 9),                  # the tunnel to the cistern room
              (32, 10, 35, 13), (32, 14, 37, 16),              # the crypt stair's passage, the stair foot
              (11, 9, 12, 21),                                 # the old tunnel between the cellars
              (5, 22, 18, 28),                                 # the south cellar (hatch B)
              (13, 18, 21, 19), (22, 16, 30, 21),              # to the cooper's store
              (31, 20, 35, 21), (36, 20, 41, 29)):             # the old drain
        g.carve(*r, "-")
    g.carve(8, 24, 12, 27, "_")                                # rot crust in the south cellar
    g.carve(37, 24, 40, 28, "_")
    g.faces(2)
    f.stairs_up(7, 2, MELMOND, "melmond_undercroft_a")
    f.stairs_up(8, 20, MELMOND, "melmond_undercroft_b")
    mist: list[dict] = []
    font(f, 1, 33, 2, gutter=[(33, y) for y in range(4, 13)], banks=[(32, 11, 35, 12)], mist=mist)
    f.stairs_down(33, 14, "ert-undercroft-b2", "arrival")
    place(f, "candelabra", 30, 4)                              # the cistern room's hint (L5), by font 1
    f.look(30, 5, "Carved over the cistern room's door, under the candles:", "WHERE THE CLEAN WATER RUNS, THE ROT WILL NOT STAY.")
    f.deco(cs3("wine_rack", 2, 2), 11, 2, on_wall=True)
    place(f, "barrels", 13, 7)
    f.look(9, 4, "A note pinned to a cask: \"The fonts kept it down when the spring ran. Find the cistern.\"",
           "Below, in another hand: \"To whoever finds this: we have gone to Pravoka. Do not open the crypt door.\"")
    f.deco(cs3("coal_heap"), 6, 27)
    f.look(15, 22, "Chalked on the cellar wall: GONE TO THE QUAY.", "The chalk is older than the ruin's own sign.")
    place(f, "barrel_tipped", 17, 27)
    place(f, "barrels", 29, 16)
    place(f, "bone_pile", 40, 29)
    f.look(37, 21, "A rat nest of straw and rags in the old drain.", "The rats have left. Even they would not stay.")
    f.npcs += [chest(N, "wine_racks", 14, 4), chest(N, "coopers_store", 23, 17), chest(N, "coal_chute", 5, 25)]
    return f, mist


def main() -> None:
    f, mist = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [7, 4], "arrival_b": [8, 22], "from_b2": [33, 16]}
    print(f.write_floor("The Undercroft B1: the cellars, the cistern room and the crypt stair.\n" + NOTE, ents,
                        table=CROFT_B1, roots=["from_b2"], backdrop="temple", extra={"mist": mist}))


if __name__ == "__main__":
    main()
