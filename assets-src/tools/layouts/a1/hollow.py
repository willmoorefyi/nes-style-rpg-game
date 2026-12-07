"""Howling Hollow (docs/CLASSIC_SITES_PLAN.md 7.1 site 4, cs04; band B1) -> assets-src/maps/a1-howling-hollow.yaml.

  python3 -I assets-src/tools/layouts/a1/hollow.py && python3 -I assets-src/tools/build_map.py a1-howling-hollow

A wolf den dug under the roots of the forest west of Cornelia (the world door `a1_hollow`). The north den's floor is
holed by two pits that drop into the warrens below (M4, one-way: no stair comes back to them); the warrens' root ramp
climbs back to the east ledge. A fox run in the west den loops back to the den mouth (M8's spike: a transition to an
entrance of its own map).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import HOLLOW, OUT, SiteFloor, art, chest, place, table_lines  # noqa: E402

N = 4
DEN = {"floor_stone": {"from": "ar_dirt", "shade": 0.85}, "rubble": {"from": "ar_temple_rubble_cool", "shade": 0.9},
       "in_wall_top": {"from": "ar_forest", "shade": 0.55}, "in_wall_face": {"from": "temple_wall_face", "hue": -150,
                                                                          "sat": 0.9, "shade": 0.8},
       "carpet": {"from": "ar_cave", "shade": 0.25}, "floor": {"from": "ar_dirt", "shade": 0.7}}
NOTE = ("Concept: a great wolf den dug among the roots of the forest west of Cornelia, its floor so riddled with "
        "burrows that parts of it have fallen into the warrens below.\n"
        "Distinct: a den mouth of packed earth and bones; a fox run that loops back to the mouth; two pits in the north "
        "den that drop into the dark; a root ledge above them reached only from below.\n"
        "Topology: the den mouth -> the west run (the fox run loops back) and the north den; the north den's two pits "
        "-> B1 (one-way); B1's root ramp -> the east ledge -> the north den.")
W, H = 48, 36
PITS = [((19, 9), "drop_west"), ((28, 9), "drop_east")]


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-howling-hollow", "Howling Hollow", W, H, script="a1/hollow.py", mats=DEN,
                  exit_to=(OUT, "a1_hollow"))
    g = f.g
    for r in ((16, 26, 31, 33), (23, 34, 24, H - 1), (3, 20, 13, 30), (14, 28, 15, 28), (16, 5, 31, 18),
              (23, 19, 24, 25), (34, 5, 44, 16), (32, 10, 33, 10)):
        g.carve(*r, "-")
    for (x, y), _e in PITS:
        g.set(x, y, "+")
    g.set(4, 21, "+")                         # the fox run's burrow
    for x, y in ((17, 32), (30, 27), (5, 29), (12, 22), (17, 6), (30, 17), (43, 15), (35, 6)):
        g.set(x, y, "%")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "a1_hollow"} for x in (23, 24)]
    f.transitions += [{"x": x, "y": y, "targetMap": "a1-howling-hollow-b1", "targetEntrance": e} for (x, y), e in PITS]
    f.transitions.append({"x": 4, "y": 21, "targetMap": f.id, "targetEntrance": "arrival"})
    for x, y in ((18, 30), (29, 31), (8, 25), (25, 14), (40, 12)):
        place(f, "bone_pile", x, y)
    place(f, "skull", 21, 16)
    for x in (18, 27, 36, 42):                     # CS-1 art: bones strung on the roots of the den walls
        f.wall(art("hanging_bones", 1, 2), x, 3)
    place(f, "skeleton_slumped", 44, 9)
    f.look(18, 9, "The floor here has fallen in. A black pit drops away among the roots.",
           "You hear water far below, and something padding.")
    f.look(3, 21, "A fox run, worn smooth, tunnels away under the roots.", "It seems to curl back toward the den mouth.")
    f.look(23, 25, "Claw marks score the earth walls, higher than a man can reach.", "Whatever leads this pack is no common wolf.")
    f.look(45, 10, "From the ledge you look down on the north den. Its pits are black mouths in the floor.",
           "Roots as thick as a man's arm make a rough ramp down into the dark behind you.")
    f.npcs += [chest(N, "west_run", 12, 29), chest(N, "ledge", 43, 6)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [23, H - 2], "ledge": [38, 6]}
    print(f.write_floor("Howling Hollow: the wolf den under the roots; the pits and the fox run.\n" + NOTE, ents,
                        table=HOLLOW, roots=["ledge"], backdrop="dark_forest"))


if __name__ == "__main__":
    main()
