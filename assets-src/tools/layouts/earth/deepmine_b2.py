"""The Duergar Deepmine B2, the Galleries and the Gap (docs/CLASSIC_SITES_PLAN.md 7.1 site 9, cs09; band B4) ->
assets-src/maps/ert-deepmine-b2.yaml.

  python3 -I assets-src/tools/layouts/earth/deepmine_b2.py && python3 -I assets-src/tools/build_map.py ert-deepmine-b2

The incline lands at the west galleries' foot, beside the ladderway up to B1's yard (one way). A chasm, the Gap, splits
the level from wall to wall; only the trestle lines cross it, one each way, on sleepers with no deck. Behind the west
galleries' second fall (CS09_BLAST_STOPE) lies the old stope; east of the Gap the foreman's hut, the east stope and the
stair down to the golem works (design sheet ~/temp/ff-game/cs3/design/site_09.md 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import DEEP_B2, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from deepmine_common import N, board, cavein, line  # noqa: E402

NOTE = ("Concept: the galleries of the No. 2 level, split by the Gap the dwarves bridged with two trestles; the old "
        "stope was blasted shut when the Delver came through.\n"
        "Distinct: the incline's foot and the ladderway up; the Gap, a chasm wall to wall, crossed by deckless trestles "
        "one way each; a drilled fall before the old stope; the foreman's hut and his letter.\n"
        "Topology: the incline's foot -> the west galleries (the fall: the old stope) -> the trestle east (a ride) -> "
        "the east galleries, the hut, the stair down to B3; the return trestle west; the ladderway up to B1.")
W, H = 52, 42
GAP = range(23, 31)
# playtest fix 2026-12-09 (CS-L113): each line winds in from its yard through two curves before the Gap
OUT_LINE = ([(17, 12), (18, 12), (19, 12), (20, 12), (20, 11), (20, 10), (21, 10), (22, 10)] + [(x, 10) for x in GAP]
            + [(31, 10), (32, 10), (32, 11)])
BACK_LINE = ([(33, 8), (33, 7), (33, 6), (32, 6), (31, 6)] + [(x, 6) for x in reversed(GAP)]
             + [(22, 6), (21, 6), (20, 6), (20, 7), (20, 8)])


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-deepmine-b2", "The Deepmine B2", W, H, script="earth/deepmine_b2.py", place="mine",
                  exit_to=("overworld", "ert_deepmine"))
    g = f.g
    for r in ((4, 4, 22, 12),                                  # the west galleries
              (9, 13, 10, 15), (4, 16, 16, 21),                # the neck and the old stope
              (31, 4, 47, 12),                                 # the east galleries
              (40, 13, 41, 15), (36, 16, 47, 21)):             # the east stope
        g.carve(*r, "-")
    for x in GAP:                                              # the Gap: void from the north face to the south wall
        for y in range(4, 13):
            g.set(x, y, "x")
    g.carve(4, 7, 13, 8, "_")                                  # the haulage track worn across the west galleries
    for x, y in ((5, 11), (16, 19), (46, 20)):
        g.set(x, y, "%")
    g.faces(2)
    f.wall(cs3("incline_mouth", 2, 2), 5, 2)
    f.look(7, 4, "The incline comes down out of the dark here. Its rails end in a buffer of old timber.",
           "Nothing would ride a cart back up that slope.")
    f.wall(cs3("ladder_to_trapdoor", 1, 2), 10, 2)
    f.transitions.append({"x": 10, "y": 4, "targetMap": "ert-deepmine-b1", "targetEntrance": "ladderway"})
    g.set(10, 4, "+")                                          # the ladder's foot, worn (drawn cells: the way up)
    g.set(11, 4, "+")
    f.look(11, 4, "The ladderway: an iron ladder up to a trapdoor in the cart yard.", "It lifts when you push.")
    conv = [line(f, "trestle_east", OUT_LINE, rail_only={(x, 10) for x in GAP}),
            line(f, "trestle_west", BACK_LINE, rail_only={(x, 6) for x in GAP}, back=True)]
    board(f, 16, 11, "TRESTLE: EAST GALLERIES.", "Painted under it: KEEP YOUR HANDS IN THE CART.")
    board(f, 34, 8, "TRESTLE: WEST GALLERIES AND THE LADDERWAY.", "Someone has scratched a tally of crossings.")
    f.look(23, 9, "The Gap. A chasm across the whole level, too deep for a lamp to find the bottom.",
           "The trestles have no deck: only sleepers over the drop.")
    cavein(f, "STOPE", 9, 13)
    board(f, 12, 11, "A painted board: FALL. THE OLD STOPE.", "Chalked under it: \"Blasted shut the night the Delver came through.\"")
    place(f, "bone_pile", 6, 18)
    f.look(14, 17, "The old stope, worked out and shored with timber.", "Picks lie where they were dropped.")
    f.look(38, 4, "The foreman's hut: a cot, a kettle and a letter never sent.", "\"The Delver will not stop.\"")
    place(f, "barrels", 45, 4)
    f.stairs_down(44, 11, "ert-deepmine-b3", "arrival")
    place(f, "crystal_cluster", 38, 20)
    f.wall(cs3("gold_vein", 2, 2), 15, 2)                      # gold in the faces the lines run under (CS-L113)
    f.wall(cs3("gold_vein", 2, 2), 42, 2)
    f.look(16, 4, "A vein of gold in the face, worked half out.", "The miners took what the carts could carry.")
    f.deco(cs3("crystal_great", 2, 2), 36, 10)
    f.deco(cs3("crystal_spire", 1, 2), 14, 10)
    f.npcs += [chest(N, "old_stope_west", 5, 17), chest(N, "old_stope_east", 15, 21), chest(N, "foreman", 39, 5),
               chest(N, "east_stope", 47, 17)]
    f.extra_conveyors = conv
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"incline_foot": [6, 5], "from_b3": [43, 11], "r_stope": [9, 15]}
    print(f.write_floor("The Deepmine B2: the galleries and the Gap.\n" + NOTE, ents, table=DEEP_B2,
                        roots=["from_b3", "r_stope"], backdrop="cave", extra={"conveyors": f.extra_conveyors}))


if __name__ == "__main__":
    main()
