"""The Duergar Deepmine B1, the Adit and the Cart Yard (docs/CLASSIC_SITES_PLAN.md 7.1 site 9, cs09; band B4) ->
assets-src/maps/ert-deepmine-b1.yaml.

  python3 -I assets-src/tools/layouts/earth/deepmine_b1.py && python3 -I assets-src/tools/build_map.py ert-deepmine-b1

The timbered mouth on the Duergar range's west face (the world door `ert_deepmine`, open with CANAL_OPEN) leads up the
adit to the haulage way. West: the office (the ledger, the tinker's schematics) and the powder magazine, where the
made-up charges still hang (CS09_CHARGES). East: the first fall across the haulage way (CS09_BLAST_HAULAGE); behind it
the cart yard, whose one cart runs down the incline to B2 (one way). The way back up is the ladderway: its trapdoor in
the yard floor opens only from below (design sheet ~/temp/ff-game/cs3/design/site_09.md 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import DEEP_B1, OUT, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from deepmine_common import N, board, cavein, line, powder_cache  # noqa: E402

NOTE = ("Concept: the dwarves' silver mine under Mount Duergar, sealed forty years ago when its eldest golem broke into "
        "the Heart; the powder is still in the magazine and the carts are still on the rails.\n"
        "Distinct: a timbered adit with the shift board and the cut bell rope; the office's ledger and the tinker's "
        "schematics; the powder magazine; a rock fall drilled for blasting; the cart yard and its incline.\n"
        "Topology: the mouth -> the adit -> the haulage way; west the office and the magazine (the charges); east the "
        "fall (blast it) -> the cart yard -> the incline cart (one way) -> B2; the ladderway up from B2 into the yard.")
W, H = 56, 44
INCLINE = [(47, 13), (47, 12), (47, 11), (47, 10)]
TRAPDOOR = (50, 24)


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-deepmine-b1", "The Deepmine B1", W, H, script="earth/deepmine_b1.py", place="mine",
                  exit_to=(OUT, "ert_deepmine"))
    g = f.g
    for r in ((21, 30, 34, 37), (27, 38, 28, H - 1),          # the adit hall and the adit
              (27, 24, 28, 29),                                # up to the haulage way
              (5, 27, 15, 33), (9, 24, 10, 26),                # the office
              (5, 6, 16, 12), (9, 13, 10, 19),                 # the powder magazine
              (43, 13, 52, 26)):                               # the cart yard
        g.carve(*r, "-")
    g.carve(10, 20, 40, 23, "_")                               # the haulage way (packed ore dust)
    g.carve(41, 21, 42, 22, "_")                               # the neck the first fall fills
    for x, y in ((24, 36), (33, 31), (6, 32), (15, 7)):
        g.set(x, y, "%")
    g.set(47, 10, "-")                                         # the incline's head, at the mouth's foot
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "ert_deepmine"} for x in (27, 28)]
    powder_cache(f, 6, 6)
    f.look(9, 6, "A notice on the magazine door: POWDER. NO NAKED LIGHTS.",
           "Under it: \"Made-up charges on the hook, for the haulage falls.\"")
    place(f, "barrels", 12, 6)
    place(f, "barrels", 14, 11)
    cavein(f, "HAULAGE", 41, 21)
    board(f, 38, 20, "A painted board: FALL. BLAST WITH THE MAGAZINE'S CHARGES.", "Behind it: the cart yard and the incline.")
    # the cart yard: the incline cart, its track down a trench to the mouth's foot (rail-only), and the trapdoor
    f.wall(cs3("incline_mouth", 2, 2), 47, 8)
    conv = [line(f, "incline", INCLINE, rail_only={(47, 12), (47, 11)}, buffer=False)]
    f.transitions.append({"x": 47, "y": 10, "targetMap": "ert-deepmine-b2", "targetEntrance": "incline_foot"})
    g.set(48, 8, "F")                                          # the mouth's east half on the face over the trench
    g.set(48, 9, "F")
    board(f, 45, 13, "INCLINE: No. 2 LEVEL. ONE WAY.", "Under the board a chevron is painted, pointing down the trench.")
    f.deco(cs3("trapdoor_shut"), *TRAPDOOR)
    f.look(TRAPDOOR[0], TRAPDOOR[1] - 1, "A trapdoor in the yard floor, with no ring on this side.",
           "It opens from below.")
    # the office, the adit hall
    f.look(13, 28, "The office ledger, open at its last page:",
           "\"Charges in the magazine for the falls. Carts run one way: climb back by the ladderway.\"")
    place(f, "barrel_tipped", 7, 28)
    f.look(8, 32, "The tinker's bench: schematics of the carts, the points and the great pump, pinned under a lamp.",
           "One sheet shows a golem's hand, the joints numbered.")
    f.look(25, 30, "The shift board, in chalk: \"SHIFT 9 DOWN: 31. UP: 0.\"", "Nobody rubbed it out.")
    place(f, "stalagmite", 22, 31)
    place(f, "skeleton_slumped", 31, 35)
    f.look(32, 36, "A dwarf in a leather cap, his pick still in his hand.", "He fell facing the way up.")
    f.look(27, 39, "Timber sets hold up the adit roof. Someone has carved a tally of shifts in a post.",
           "The planks that barred the mouth lie split in the dust.")
    place(f, "crystal_cluster", 51, 25)
    f.npcs += [chest(N, "tinker_desk", 6, 30), chest(N, "lamp_store", 51, 14)]
    f.extra_conveyors = conv
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [27, H - 2], "ladderway": [49, 24], "cs09_anchor_tinker": [9, 31], "cs09_anchor_ninja": [45, 19]}
    print(f.write_floor("The Deepmine B1: the adit, the magazine and the cart yard.\n" + NOTE, ents,
                        table=DEEP_B1, roots=["ladderway", [47, 10]], backdrop="cave",
                        extra={"conveyors": f.extra_conveyors}))


if __name__ == "__main__":
    main()
