"""The Gloam Caverns B3, the Gaoler's Cells (docs/CLASSIC_SITES_PLAN.md 7.1 site 8, cs08; band B3) ->
assets-src/maps/elf-gloam-b3.yaml.

  python3 -I assets-src/tools/layouts/elf/gloam_b3.py && python3 -I assets-src/tools/build_map.py elf-gloam-b3

The Last Drop from the Gullet (B2) lands in the deepest cells, where the keep's last gaoler still keeps his
prisoners, who are only bones. A row of rock-cut cells, one torn open; the gaoler's chamber behind its one door, the
boss cell (CS-L15): the Gloam Gaoler and two shadows. From the chamber the gaolers' own rope climbs to B1's gallery
(one way), the only way out but EXIT.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_elf_common import GLOAM_B3, OUT, SiteFloor, chest, cs2, place, table_lines  # noqa: E402
from gloam_b2 import rope  # noqa: E402

N = 8
NOTE = ("Concept: the Gaoler's own cells at the bottom of the Gloam, where the murderers dropped down the Gullet were "
        "kept, and where the keep's last gaoler still walks in his chains.\n"
        "Distinct: a landing under the Last Drop; a row of rock-cut cells with cages and fettered bones, one torn open "
        "from the inside; the gaoler's chamber with its rusted keys; a bat roost off it.\n"
        "Topology: the landing (from B2's Last Drop, one-way) -> the row of cells (the open cell east) -> the one door, "
        "the boss -> the chamber, the boss chest, the roost; the gaolers' rope climbs to B1's gallery (one-way).")
W, H = 40, 32
BOSS = (19, 12)
CELLS_X = (9, 12, 15, 23, 26, 29)


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-gloam-b3", "The Gloam B3", W, H, script="elf/gloam_b3.py", place="cavern",
                  exit_to=(OUT, "elf_gloam"))
    g = f.g
    for r in ((14, 1, 25, 2), (19, 3, 19, 5),               # the landing hall (L23: a 3-row wall to the cells)
              (8, 6, 30, 7),                                 # the row of cells
              (31, 6, 31, 6), (32, 5, 36, 8),                # the open cell
              (19, 8, 19, 13),                               # the passage to the chamber's one door
              (12, 14, 27, 20), (28, 16, 28, 17), (29, 15, 35, 19)):   # the chamber, the roost
        g.carve(*r, "-")
    for x in CELLS_X:                                        # the rock-cut cells south of the row
        g.carve(x, 8, x, 9, "-")
    for x, y in ((24, 2), (8, 7), (14, 19), (34, 19), (36, 5)):
        g.set(x, y, "%")
    g.faces(2)
    f.deco(cs2("shaft_landing"), 19, 1, walkable_rows=[0])
    f.look(18, 1, "A heap of rubble and old bones where you landed. Grey light falls from the shaft far above.",
           "There is no climbing back that way.")
    for x in CELLS_X:
        place(f, "cage_floor", x, 9)
    place(f, "skeleton_slumped", 17, 6)
    f.look(12, 8, "A cell cut in the rock, its bars rusted open.", "A name is scratched on the wall inside, over and over.")
    f.look(31, 6, "This cell's door has been torn from its hinges, from the inside.",
           "Whatever was kept in here got out. It did not get far.")
    f.boss(*BOSS, ["gloam_gaoler", "shadow", "shadow"], "The Gloam Gaoler rises in his chains! \"Back to your cells!\"")
    f.look(BOSS[0] + 1, BOSS[1] - 4, "Chains run along the floor through the chamber's one door.",
           "Something drags them, slowly, somewhere on the far side.")
    rope(f, 24, 12, "g_gaoler")
    f.look(14, 15, "A ring of keys hangs on a nail, every key rusted solid.",
           "The Gaoler never needed them. Nothing here ever left.")
    place(f, "wall_chains", 15, 12)
    place(f, "wall_chains", 22, 12)
    f.wall(cs2("bat_roost"), 32, 14)
    f.wall(cs2("bat_roost"), 34, 14)
    place(f, "bone_pile", 26, 19)
    place(f, "skull", 27, 6)
    f.deco(cs2("guano_heap"), 35, 17)
    f.npcs += [chest(N, "open_cell", 35, 6, last=True), chest(N, "gaoler", 16, 17, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"landing": [19, 1], "cs08_anchor_necromancer": [32, 16]}
    print(f.write_floor("The Gloam B3: the Gaoler's cells and chamber.\n" + NOTE, ents, table=GLOAM_B3,
                        roots=["landing"], backdrop="cave"))


if __name__ == "__main__":
    main()
