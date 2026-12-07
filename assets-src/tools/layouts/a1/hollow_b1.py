"""Howling Hollow B1, the warrens (docs/CLASSIC_SITES_PLAN.md 7.1 site 4, cs04; band B1) ->
assets-src/maps/a1-howling-hollow-b1.yaml.

  python3 -I assets-src/tools/layouts/a1/hollow_b1.py && python3 -I assets-src/tools/build_map.py a1-howling-hollow-b1

The warrens under the den. The north den's two pits land in the west and east warrens (no way back up there); both
join the root chamber, whose ramp climbs to the hollow's east ledge, and the long hall south of it, where the pack's
grey alpha holds the bone den.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import DEN as DEN_TABLE, OUT, SiteFloor, art, chest, place, table_lines  # noqa: E402
from hollow import DEN as MATS  # noqa: E402

N = 4
NOTE = ("Concept: the warrens under Howling Hollow, where the pack sleeps among the bones of what it has dragged "
        "down from the forest.\n"
        "Distinct: two warrens under the den's pits; a root chamber whose roots climb back to the surface; a long "
        "hall and a bone den behind a single gap, held by the grey alpha.\n"
        "Topology: the pits -> the west and east warrens -> the root chamber (its ramp -> the hollow's east ledge) -> "
        "the long hall -> the gap (the boss) -> the bone den (the boss chest).")
W, H = 40, 30


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-howling-hollow-b1", "Howling Hollow B1", W, H, script="a1/hollow_b1.py", mats=MATS,
                  exit_to=(OUT, "a1_hollow"))
    g = f.g
    for r in ((3, 5, 13, 14), (26, 5, 36, 14), (15, 4, 24, 8), (14, 6, 14, 6), (25, 6, 25, 6), (19, 9, 19, 15),
              (5, 16, 34, 22), (19, 23, 19, 24), (14, 25, 25, 27)):
        g.carve(*r, "-")
    for x, y in ((4, 6), (35, 7), (8, 21), (30, 17), (24, 27), (12, 12)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(19, 2, "a1-howling-hollow", "ledge")
    for x, y in ((6, 9), (30, 10), (10, 18), (28, 20), (15, 26), (23, 25)):
        place(f, "bone_pile", x, y)
    place(f, "skull", 17, 26)
    for x in (6, 30, 16, 22):                      # CS-1 art: the warrens' strung bones
        f.wall(art("hanging_bones", 1, 2), x, 3 if x in (6, 30) else 14)
    place(f, "stalagmite", 22, 17)
    f.boss(19, 23, ["grey_alpha", "wolf", "wolf"],
           "A grey wolf the size of a pony rises from the bones, its pack at its flanks: the Grey Alpha.")
    f.look(18, 3, "Roots as thick as ropes climb the chamber wall to a gap of daylight above.",
           "It is a hard climb, but it leads back up to the den.")
    f.look(2, 9, "You landed hard in loose earth and old fur. The pit above is far out of reach.",
           "The only way on is through the warrens.")
    f.look(37, 9, "The east warren smells of wet fur and blood.", "Gnawed bones lie in heaps along its walls.")
    f.npcs += [chest(N, "west_warren", 4, 13), chest(N, "root_chamber", 23, 7), chest(N, "east_warren", 35, 13, last=True),
               chest(N, "bone_den", 22, 26, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"drop_west": [8, 7], "drop_east": [31, 7], "from_hollow": [19, 5], "bone_den": [20, 26],
            "cs04_anchor_beastmaster": [16, 25]}
    print(f.write_floor("Howling Hollow B1: the warrens and the bone den.\n" + NOTE, ents, table=DEN_TABLE,
                        roots=["drop_east", "bone_den"], backdrop="dark_forest"))


if __name__ == "__main__":
    main()
