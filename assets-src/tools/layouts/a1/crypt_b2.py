"""Erdrick's Crypt B2 (docs/CLASSIC_SITES_PLAN.md 7.1 site 1, cs01; band B1) -> assets-src/maps/a1-erdrick-crypt-b2.yaml.

  python3 -I assets-src/tools/layouts/a1/crypt_b2.py && python3 -I assets-src/tools/build_map.py a1-erdrick-crypt-b2

The lower crypt. A worn plate at the end of the west gallery (M3, a sequence of one cell) sinks under the party's
weight and opens the sealed passage from the antechamber into the bier hall, where the Grave Warden waits.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import CRYPT_B2, OUT, SiteFloor, art, chest, place, table_lines  # noqa: E402

N = 1
NOTE = ("Concept: the crypt's lower vault, where Erdrick's own companions lie round an empty bier kept for the hero "
        "who never came back to it.\n"
        "Distinct: a worn stone plate at the end of a dead-end gallery that sinks underfoot and opens a sealed "
        "passage; a long bier hall with an empty bier and a ring of urns.\n"
        "Topology: B2 (the stair from B1) -> the antechamber; the west gallery's plate opens the passage south -> "
        "the bier hall (the boss, the boss chest); the east gallery is a dead end with a chest.")
W, H = 40, 32
PLATE = (4, 13)
PASSAGE = [(19, y) for y in range(11, 16)]
FP = f"CS{N:02d}_PLATE"


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-erdrick-crypt-b2", "Erdrick's Crypt B2", W, H, script="a1/crypt_b2.py", place="crypt",
                  exit_to=(OUT, "a1_crypt"))
    g = f.g
    for x0, y0, x1, y1 in ((15, 5, 24, 10), (12, 7, 14, 7), (3, 5, 11, 14), (25, 8, 27, 8), (28, 5, 36, 12),
                           (8, 16, 31, 28)):
        g.carve(x0, y0, x1, y1, "-")
    g.set(*PLATE, "+")
    for x, y in ((5, 6), (33, 11), (9, 27), (30, 17), (16, 9)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(19, 3, "a1-erdrick-crypt-b1", "from_b2")
    f.patch("cs01_passage", FP, PASSAGE)
    f.deco(art("pressure_plate_raised"), *PLATE, block=False)      # CS-1 art: raised, then sunk (a patch on its flag)
    f.patch("cs01_plate_sunk", FP, [PLATE], ground="+",
            objects=[{"type": "deco", "parts": art("pressure_plate_sunk"), "x": PLATE[0], "y": PLATE[1], "block": False}])
    f.sequences.append({"id": "cs01_plate", "cells": [list(PLATE)], "flag": FP,
                        "text": ["The stone sinks under your feet with a dull click.",
                                 "Far off, something heavy slides aside."]})
    f.deco([["altar_l", "altar_r"]], 19, 24)
    for x, y in ((10, 18), (28, 18), (10, 26), (28, 26)):
        place(f, "sealed_coffin", x, y)
    place(f, "bone_pile", 3, 9)
    place(f, "skull", 35, 6)
    place(f, "wall_torch", 16, 3)
    place(f, "wall_torch", 23, 3)
    place(f, "cobweb", 4, 3)
    f.boss(19, 16, ["grave_warden", "zombie", "zombie"],
           "A tall shape in grave linen rises from the bier hall's dust: the Grave Warden, and its dead about it.")
    f.inspect.append({"x": PLATE[0], "y": PLATE[1], "text": [   # CS-1L (L1): the plate answers, raised or sunk
        {"condition": FP, "text": ["The worn plate has sunk flush with the floor.", "Somewhere to the east, the way is open."]},
        {"text": ["A worn stone plate is set into the floor here, polished by the feet of mourners.",
                  "It sits a finger's breadth higher than the flags round it."]}]})
    f.look(19, 11, *("The south wall of the antechamber is one smooth slab, without a joint or a handle.",
                     "Dust lies thick along its foot, except in one clean line."))
    f.look(19, 24, "The bier is empty. A plain sword is carved on its lid, and a name worn away.",
           "Fresh flowers would not look out of place here.")
    f.look(7, 22, "A row of urns stands along the wall, sealed with wax and lead.",
           "One urn's seal has been broken and pressed shut again.")
    f.npcs += [chest(N, "west_gallery", 10, 6), chest(N, "east_gallery", 35, 11, last=True),
               chest(N, "bier", 22, 27, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [19, 5], "bier_hall": [19, 20], "cs01_anchor_warlock": [9, 22]}
    print(f.write_floor("Erdrick's Crypt B2: the lower vault; the plate and the bier hall.\n" + NOTE, ents,
                        table=CRYPT_B2, roots=["bier_hall"]))


if __name__ == "__main__":
    main()
