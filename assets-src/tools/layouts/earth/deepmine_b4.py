"""The Duergar Deepmine B4, the Heart (docs/CLASSIC_SITES_PLAN.md 7.1 site 9, cs09; band B4) ->
assets-src/maps/ert-deepmine-b4.yaml.

  python3 -I assets-src/tools/layouts/earth/deepmine_b4.py && python3 -I assets-src/tools/build_map.py ert-deepmine-b4

The stair from the east platform comes down into the Delver's fresh diggings, clawed tunnels that wind up both ways to
a long gallery; north of it the floor has fallen away into the Rift, a chasm over the deepest old workings (the map's
depth layers, as B2's Gap), and across it lies the Heart, a cavern of glowing ore and raw clay where the Deep Delver
still digs. The only way over is the dwarves' old Heart line, a deckless trestle whose cart went down with the floor:
walked on its sleepers, with one bend, to the Heart's rim, where the Delver waits (the boss on the landing) (design
sheet ~/temp/ff-game/cs3/design/site_09.md 3; playtest fix 3 2026-12-10, CS-L152: the Rift and the walked trestle
replace the hand-dug arch, no gate or chest changed).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import DEEP_B4, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from deepmine_common import N, board, footbridge  # noqa: E402

NOTE = ("Concept: the bottom of the Deepmine, where the eldest golem was told to dig until the lode ran out and broke "
        "into the Heart, a vein of living clay; it is digging still.\n"
        "Distinct: clawed tunnels with no timber; a long gallery of the Delver's diggings; the Rift, where the diggings "
        "broke into the deep workings, crossed by the old Heart line's open trestle on foot; the Heart itself, raw clay "
        "round a seam of ore that glows from inside.\n"
        "Topology: the stair from B3 -> the arrival hall -> two clawed tunnels up -> the diggings (two chests) -> the "
        "trestle over the Rift -> its landing (the Deep Delver) -> the Heart (the boss chest, the ore seam).")
W, H = 48, 46
BOSS = (23, 11)
# CS-L152: the Heart line, from its buffer in the diggings north over the Rift, one bend, to the Heart's rim
BRIDGE = [(30, 22)] + [(30, y) for y in range(21, 15, -1)] + [(x, 16) for x in range(29, 22, -1)] + \
    [(23, y) for y in range(15, 10, -1)]


def rift() -> set[tuple[int, int]]:
    """The Rift: every column from the Heart's south edge (row 12) down to the diggings' floor (row 21) where it meets
    them (x 15-33), shallower towards its rounded ends (`ENDS`: column -> (top, bottom)); its rims are made ragged at px
    scale by the compiler's lip (tools/depth_bake.py). Each column is void through both of the diggings' face rows or
    neither, with a wall top above them (no one-row or loose face)."""
    out = set()
    for x in range(10, 38):
        top, bot = ENDS.get(x, (12, 20))
        out |= {(x, y) for y in range(top, bot + 1)}
    return out


# the Rift's ends: column -> (top row, bottom row); the columns between run from row 12 to row 20
ENDS = {10: (14, 15), 11: (13, 16), 12: (13, 16), 13: (12, 17), 14: (12, 17),
        34: (12, 17), 35: (12, 17), 36: (13, 16), 37: (14, 15)}


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-deepmine-b4", "The Deepmine B4", W, H, script="earth/deepmine_b4.py", place="mine",
                  exit_to=("overworld", "ert_deepmine"))
    g = f.g
    for r in ((18, 38, 28, 43),                                # the arrival hall
              (8, 26, 9, 40), (10, 39, 17, 40),                # the west clawed tunnel
              (37, 26, 38, 40), (29, 39, 36, 40),              # the east clawed tunnel
              (8, 21, 38, 25),                                 # the Delver's diggings
              (14, 4, 34, 11)):                                # the Heart
        g.carve(*r, "-")
    g.carve(15, 6, 33, 10, "_")                                # raw clay floor of the Heart
    for x, y in ((12, 23), (33, 24), (9, 31), (38, 34), (16, 9), (32, 7)):
        g.set(x, y, "%")
    g.faces(2)
    for x, y in sorted(rift()):                                # the Rift: void to the depths (after the faces: no
        if g[x, y] in "WF":                                    # face is drawn over it; its rims are the compiler's)
            g.set(x, y, "x")
    footbridge(f, BRIDGE)
    board(f, 31, 21, "THE HEART LINE. NO CART: WALK THE SLEEPERS.", "Chalked under it: \"The Delver is on the far side.\"")
    f.look(27, 20, "The diggings end in the Rift. The floor went down with the old Heart line's cart.",
           "Far below, lamps still burn in the deepest workings.")
    f.stairs_up(22, 36, "ert-deepmine-b3", "from_b4")
    f.wall(cs3("ore_seam", 2, 1), 19, 3)
    f.look(25, 12, "The Rift, from the Heart's rim. The rock of the rim is not cut: it was dug by hands.", "The trestle is the only way back over.")
    f.boss(*BOSS, ["deep_delver", "mummy", "mummy"], "The Deep Delver turns from the Heart, still digging!")
    f.look(10, 27, "Claw marks score the tunnel walls, each furrow as wide as a pick.", "No timber holds this roof.")
    place(f, "skeleton_slumped", 35, 22)
    place(f, "bone_pile", 11, 22)
    place(f, "crystal_cluster", 15, 5)
    place(f, "crystal_cluster", 33, 9)
    f.npcs += [chest(N, "west_diggings", 8, 22), chest(N, "east_diggings", 38, 22, last=True),
               chest(N, "heart", 30, 5, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [22, 38], "cs09_anchor_summoner": [20, 5]}
    cells = rift()
    xs, ys = [c[0] for c in cells], [c[1] for c in cells]
    depth = {"rects": [[min(xs) - 1, min(ys), max(xs) + 1, max(ys) + 1]],
             "layers": [{"image": "deepmine_far", "factor": 0.4}, {"image": "deepmine_mid", "factor": 0.65}]}
    print(f.write_floor("The Deepmine B4: the Delver's diggings, the Rift and the Heart.\n" + NOTE, ents, table=DEEP_B4,
                        roots=["cs09_anchor_summoner"], backdrop="abandoned_castle", extra={"depth": depth}))


if __name__ == "__main__":
    main()
