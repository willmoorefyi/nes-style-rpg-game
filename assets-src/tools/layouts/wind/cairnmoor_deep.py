"""Cairnmoor B2 and B3, the deep barrows (docs/CLASSIC_SITES_PLAN.md 7.1 site 22, cs22; band B7) ->
assets-src/maps/wnd-cairnmoor-b2.yaml, wnd-cairnmoor-b3.yaml.

  python3 -I assets-src/tools/layouts/wind/cairnmoor_deep.py && python3 -I assets-src/tools/build_map.py wnd-cairnmoor-b2

Design sheet ~/temp/ff-game/cs7/design/site_22.md 5. B2, the gallery of kings: the stair from under the capstone ->
the long gallery of burial niches and grave slabs (two chests; the necromancer's floor) -> the peat pools' crossing on
the flagstones -> the ossuary (two chests) -> the stair down. B3, the thane's barrow: the stair foot -> a timber
trackway over the black peat pool before the hall, where the Barrow Thane comes out to meet the party with two
ghasts (playtest fix 4, CS-L161: the old 2-wide passage let a party walk round him) -> the thane's hall (the boss
chest; the warlock's floor).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import CAIRN_2, OUT, chest, cs7, floor, table_lines  # noqa: E402
from sites.site_span import pit, span  # noqa: E402

N = 22
EXIT = (OUT, "wnd_cairn_1")
SCRIPT = "wind/cairnmoor_deep.py"
NOTE = ("Concept: under the moot hall the moor's kings lie in a long gallery, and under them all the last thane, "
        "who swore to keep the barrows when the others slept.\n"
        "Distinct: peat-dark walls held by roots, burial niches in rows, grave slabs, black peat pools, urns and "
        "bones; the thane's throne of turf and stone between standing stones.\n"
        "Topology: the capstone stair -> B2 the gallery -> the peat crossing -> the ossuary -> the stair down -> B3 "
        "the barrow passage -> the thane's hall -> the Barrow Thane.\n")


def b2():
    f = floor(N, "wnd-cairnmoor-b2", "Cairnmoor B2, the gallery of kings", 44, 34, SCRIPT, "cairnmoor", EXIT)
    g = f.g
    for r in ((4, 4, 13, 10),                                  # the stair foot
              (8, 11, 9, 13), (4, 14, 39, 21),                 # the gallery of kings
              (34, 22, 35, 24), (20, 25, 39, 31)):             # the ossuary
        g.carve(*r, "-")
    g.carve(18, 15, 27, 20, "≈")                               # the peat pools across the gallery
    for x in range(18, 28):                                    # the laid flags over them
        g.set(x, 17, "_")
        g.set(x, 18, "_")
    g.faces(2)
    f.stairs_up(6, 2, "wnd-cairnmoor-b1", "from_b2")
    f.look(9, 5, "The stair climbs back to the moot hall and its lifted capstone.")
    for x, y in ((10, 2), (12, 2), (30, 12), (35, 12)):
        f.deco(cs7("burial_niche", 1, 2), x, y, on_wall=True)
    for x in (7, 12, 31, 37):
        f.deco(cs7("grave_slab", 1, 2), x, 15)
    f.look(16, 17, "Black peat water fills the gallery from wall to wall. Old flagstones run across it.",
           "Something pale lies at the bottom: bones, and a crown.")
    for x, y in ((5, 20), (38, 20), (21, 26), (38, 26)):
        f.deco(cs7("urn_heap"), x, y)
    for x, y in ((24, 30), (30, 27), (26, 26)):
        f.deco(cs7("bone_heap"), x, y)
    f.deco(cs7("grave_goods", 2, 1), 32, 30)
    f.deco(cs7("root_curtain", 1, 2), 25, 23, on_wall=True)
    f.stairs_down(36, 28, "wnd-cairnmoor-b3", "arrival")
    chests = [chest(N, "gallery_west", 4, 17), chest(N, "gallery_east", 39, 14), chest(N, "ossuary_west", 20, 31),
              chest(N, "ossuary_east", 39, 31)]
    return f, {"arrival": [8, 6], "from_b3": [36, 30], "cs22_anchor_necromancer": [14, 20]}, chests


def b3():
    f = floor(N, "wnd-cairnmoor-b3", "Cairnmoor B3, the thane's barrow", 44, 34, SCRIPT, "cairnmoor", EXIT)
    g = f.g
    for r in ((15, 25, 30, 31),                                # the stair foot
              (8, 5, 35, 18)):                                 # the thane's hall
        g.carve(*r, "-")
    g.carve(14, 8, 29, 16, "_")
    stair = {(x, y) for x in range(27, 31) for y in range(22, 26)}
    pit(f, 20, 19, 24, 7, 7, seed=2203, keep=stair)          # the black peat pool before the hall (CS-L163)
    g.faces(2)
    boss = span(f, "log_walk", 20, 19, 24, "south")
    f.stairs_up(28, 23, "wnd-cairnmoor-b2", "from_b3")
    for x, y in ((16, 27), (24, 28), (18, 30)):
        f.deco(cs7("peat_cairn"), x, y)
    for x, y in ((12, 8), (31, 8), (12, 14), (31, 14)):
        f.deco(cs7("standing_stone", 1, 2), x, y)
    f.deco(cs7("thane_throne", 2, 2), 21, 6)
    f.look(21, 7, "The thane's throne of turf and stone. A sword lies across its arms, and its seat is warm.",
           "Words cut in the stone behind it: \"I KEEP THE BARROWS. I DO NOT SLEEP.\"")
    for x in (10, 33):
        f.deco(cs7("torn_banner", 1, 2), x, 3, on_wall=True)
    f.deco(cs7("effigy_bier", 1, 2), 9, 10)
    f.deco(cs7("grave_goods", 2, 1), 33, 17)
    f.look(19, 24, "A trackway of split logs, pegged into the peat, runs out over the black pool to the hall.",
           "The old moor-folk laid such roads for their dead. One man walks it at a time.")
    f.boss(*boss, ["barrow_thane", "ghast", "ghast"],
           "The logs sink under a heavy tread. The thane comes down the trackway, sword drawn, his ghasts at his heels: "
           "the Barrow Thane!")
    # the last and the boss chest close the site's list (siteTreasure: their draw order)
    chests = [chest(N, "stair_foot", 30, 31), chest(N, "hall_west", 8, 17, last=True), chest(N, "throne", 24, 7, boss=True)]
    return f, {"arrival": [28, 25], "cs22_anchor_warlock": [33, 11]}, chests


def main() -> None:
    for build, head in ((b2, "Cairnmoor B2: the gallery of kings and the ossuary.\n"),
                        (b3, "Cairnmoor B3: the thane's barrow.\n")):
        f, ents, chests = build()
        f.npcs += chests
        print(table_lines(chests))
        print(f.write_floor(head + NOTE, ents, table=CAIRN_2, backdrop="evil_temple"))


if __name__ == "__main__":
    main()
