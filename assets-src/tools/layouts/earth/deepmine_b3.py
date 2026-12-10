"""The Duergar Deepmine B3, the Golem Works and the Clay Sink (docs/CLASSIC_SITES_PLAN.md 7.1 site 9, cs09; band B4)
-> assets-src/maps/ert-deepmine-b3.yaml.

  python3 -I assets-src/tools/layouts/earth/deepmine_b3.py && python3 -I assets-src/tools/build_map.py ert-deepmine-b3

The stair from B2 comes down into the golem works: rune moulds, the golem bench. South of the works the clay sink, wet
living clay from wall to wall, holds the two platforms; one cart at the junction rides to either, as the points
lever throws it (CS09_POINTS: LEFT to the west platform's chests, RIGHT to the east platform, the third fall and the
stair down). Each platform has a return cart to the works (design sheet ~/temp/ff-game/cs3/design/site_09.md 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import DEEP_B3, WALL, SiteFloor, chest, cs3, deco_at, place, table_lines  # noqa: E402
from deepmine_common import N, board, cavein, line  # noqa: E402

NOTE = ("Concept: the golem works, where the dwarves shaped their clay diggers and woke them with a rune; below the "
        "works the clay sink, the living clay that leaked up from the Heart.\n"
        "Distinct: rune moulds and the golem bench (its chalked warning); the clay sink from wall to wall with two lines "
        "across it from one junction; the points and their lever; two platforms with return carts.\n"
        "Topology: the stair from B2 -> the works; the junction cart: points LEFT -> the west platform (two chests, a "
        "return cart), RIGHT -> the east platform -> the third fall -> the stair down to B4 (a return cart).")
W, H = 52, 42
POINTS = f"CS{N:02d}_POINTS"
CART = (24, 12)
STEM = [(24, y) for y in range(13, 18)]
JUNCTION = (24, 18)
# playtest fix 2026-12-09 (CS-L113): the two lines wind across the clay, each round a crystal outcrop and a gold-ore
# heap, instead of running straight along row 18
LEFT = ([CART, *STEM, JUNCTION] + [(x, 18) for x in range(23, 19, -1)] + [(20, y) for y in (17, 16, 15, 14)]
        + [(x, 14) for x in range(19, 14, -1)] + [(15, y) for y in (15, 16, 17, 18)] + [(x, 18) for x in (14, 13, 12)]
        + [(12, 19), (12, 20), (12, 21)])
RIGHT = ([CART, *STEM, JUNCTION] + [(x, 18) for x in range(25, 29)] + [(28, y) for y in (17, 16, 15, 14)]
         + [(x, 14) for x in range(29, 34)] + [(33, y) for y in (15, 16, 17, 18)] + [(x, 18) for x in (34, 35, 36)]
         + [(36, 19), (36, 20), (36, 21)])
# the outcrops the lines wind round (on the clay, blocking): crystals west, gold ore east, and more along the walls
OUTCROPS = [("crystal_great", 2, 2, 17, 16), ("crystal_spire", 1, 2, 13, 15), ("crystal_spire", 1, 2, 22, 14),
            ("crystal_great", 2, 2, 8, 14), ("gold_boulder", 2, 1, 30, 16), ("gold_heap", 1, 1, 31, 17),
            ("gold_boulder", 2, 1, 38, 15), ("gold_heap", 1, 1, 26, 15), ("crystal_spire", 1, 2, 39, 17)]
BACK_W = [(6, 21)] + [(6, y) for y in range(20, 12, -1)] + [(6, 12)]
BACK_E = [(42, 21)] + [(42, y) for y in range(20, 12, -1)] + [(42, 12)]
LEVER = (26, 9)


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-deepmine-b3", "The Deepmine B3", W, H, script="earth/deepmine_b3.py", place="mine",
                  exit_to=("overworld", "ert_deepmine"))
    f.mats = {**f.mats, "water": {"from": "cs3t_mine_clay"}}   # the clay sink (wet clay, blocked; it glistens)
    g = f.g
    for r in ((4, 4, 44, 12),                                  # the golem works
              (4, 21, 18, 28), (30, 21, 44, 28),               # the west and east platforms
              (38, 29, 39, 31), (33, 32, 44, 37)):             # the neck of the third fall, the deep workings
        g.carve(*r, "-")
    g.rect(4, 13, 44, 20, "~")                                 # the clay sink, wall to wall
    g.carve(8, 6, 40, 7, "_")                                  # the works' cart road
    g.faces(2)
    f.stairs_up(20, 2, "ert-deepmine-b2", "from_b3")
    conv = [line(f, "points_left", LEFT, flag=POINTS, skip={JUNCTION}),
            line(f, "points_right", RIGHT, skip={CART, JUNCTION, *STEM}),
            line(f, "return_west", BACK_W, back=True), line(f, "return_east", BACK_E, back=True)]
    f.deco(cs3("points_right"), *JUNCTION, on_water=True, block=False)
    f.patch("cs09_points", POINTS, [JUNCTION], ground="~", objects=[deco_at("points_left", *JUNCTION, on_water=True, block=False)])
    f.deco(cs3("points_lever_right", 1, 2), *LEVER, behind_rows=0)
    f.patch("cs09_points_lever", POINTS, [LEVER, (LEVER[0], LEVER[1] + 1)], terrain=WALL,
            objects=[deco_at("points_lever_left", *LEVER, 1, 2, behind_rows=0)])
    f.look(LEVER[0], LEVER[1] + 1, {"condition": POINTS, "text": ["The points lever, thrown to the LEFT line.",
                                                                 "Its plate: LEFT: WEST PLATFORM. RIGHT: DEEP WORKINGS."]},
           {"text": ["The points lever, thrown to the RIGHT line.", "Its plate: LEFT: WEST PLATFORM. RIGHT: DEEP WORKINGS."]},
           toggleFlag=POINTS, onText=["You throw the lever. The points clank over to the LEFT line."],
           offText=["You throw the lever. The points clank back to the RIGHT line."])
    board(f, 22, 10, "JUNCTION: THE POINTS DECIDE.", "LEFT: WEST PLATFORM. RIGHT: DEEP WORKINGS.")
    board(f, 8, 21, "RETURN: THE WORKS.", "A chalk arrow points north across the clay.")
    board(f, 40, 21, "RETURN: THE WORKS.", "A chalk arrow points north across the clay.")
    f.look(30, 12, "The clay sink. Wet clay heaves slowly from wall to wall.", "It moves when you are not looking.")
    f.deco(cs3("golem_mould", 2, 1), 10, 4, behind_rows=0)
    f.deco(cs3("golem_mould", 2, 1), 13, 4, behind_rows=0)
    f.look(12, 5, "A clay mould of a great hand, the size of a door.", "A rune is cut in its palm.")
    f.deco(cs3("rune_bench", 2, 1), 33, 4, behind_rows=0)
    f.look(35, 5, "Clay tablets on the bench, each with one rune. One is cracked across.",
           "Under it, in chalk: NEVER THE STOP-RUNE AGAIN.")
    for piece, w, h, x, y in OUTCROPS:
        f.deco(cs3(piece, w, h), x, y, on_water=True)
    f.wall(cs3("gold_vein", 2, 2), 28, 2)
    f.look(29, 4, "A vein of gold in the works' north wall, half worked out.", "A pick still hangs in it.")
    cavein(f, "DEEP", 38, 29)
    board(f, 36, 27, "A painted board: FALL. BLAST WITH THE MAGAZINE'S CHARGES.", "The deep workings lie beyond it.")
    f.stairs_down(40, 35, "ert-deepmine-b4", "arrival")
    place(f, "skeleton_slumped", 34, 33)
    place(f, "crystal_cluster", 16, 27)
    f.npcs += [chest(N, "works_bench", 37, 5), chest(N, "west_platform_a", 4, 25), chest(N, "west_platform_b", 17, 22)]
    f.extra_conveyors = conv
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [20, 5], "from_b4": [39, 37], "r_west": [10, 24], "r_east": [33, 24], "r_deep": [38, 31]}
    print(f.write_floor("The Deepmine B3: the golem works and the clay sink.\n" + NOTE, ents, table=DEEP_B3,
                        roots=["from_b4", "r_west", "r_east", "r_deep"], backdrop="cave",
                        extra={"conveyors": f.extra_conveyors}))


if __name__ == "__main__":
    main()
