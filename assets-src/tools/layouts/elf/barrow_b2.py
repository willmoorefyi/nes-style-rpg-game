"""The Elfheim Royal Barrow B2 (docs/CLASSIC_SITES_PLAN.md 7.1 site 5, cs05; band B2; design sheet
~/temp/ff-game/cs2/design/site_05.md) -> assets-src/maps/elf-royal-barrow-b2.yaml.

  python3 -I assets-src/tools/layouts/elf/barrow_b2.py && python3 -I assets-src/tools/build_map.py elf-royal-barrow-b2

The Hall of Sleepers, wholly dark (M7). Two lamp seams in its north wall: the lamp-wrights' vault (`CS05_SEAM_VAULT`,
a dead end with two chests) and the passage to the king's barrow (`CS05_SEAM_SLEEPERS`, the only way to B3). A side
crypt off the hall's west end is open.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from barrow_common import GLYPH, N, dark, sconce, seam  # noqa: E402
from cs_elf_common import BARROW_B2, SiteFloor, chest, cs2, place, table_lines  # noqa: E402

NOTE = ("Concept: the Hall of Sleepers, where Elfheim's honoured dead lie on moonstone biers under shrouds of silver "
        "leaves, each with a lamp that went out in one night.\n"
        "Distinct: two ranks of biers in a hall wholly dark; grave niches and goods along its walls; two hidden doors "
        "that only the lamp shows, one to the lamp-wrights' vault and one to the passage down.\n"
        "Topology: B2 (the stair from B1) -> the hall; the vault seam -> the vault (a dead end); the sleepers' seam -> "
        "the passage -> the stair down -> B3. The side crypt is open.")
W, H = 48, 38
VAULT_X, SLEEP_X, FACE = 12, 26, 13


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-royal-barrow-b2", "The Royal Barrow B2", W, H, script="elf/barrow_b2.py", place="barrow",
                  exit_to=("elfheim", "elfheim_barrow"))
    g = f.g
    for r in ((34, 22, 41, 26), (33, 24, 33, 24), (8, 14, 32, 26), (2, 18, 6, 22), (7, 20, 7, 20),
              (9, 6, 15, 10), (23, 6, 29, 10), (30, 8, 36, 8), (36, 2, 37, 7), (38, 2, 44, 6), (20, 27, 20, 28), (10, 29, 30, 33)):
        g.carve(*r, "-")
    for x, y in ((9, 25), (31, 15), (3, 21), (44, 5), (24, 9), (14, 7)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(37, 20, "elf-royal-barrow-b1", "from_b2")
    f.deco([["stairwell_0_0", "stairwell_0_1"], ["stairwell_1_0", "stairwell_1_1"]], 41, 3, walkable_rows=[0])
    f.transitions += [{"x": x, "y": 3, "targetMap": "elf-royal-barrow-b3", "targetEntrance": "arrival"} for x in (41, 42)]
    seam(f, "cs05_seam_vault", "CS05_SEAM_VAULT", VAULT_X, FACE, 3)
    seam(f, "cs05_seam_sleepers", "CS05_SEAM_SLEEPERS", SLEEP_X, FACE, 3)
    f.look(VAULT_X - 2, FACE, *GLYPH)
    f.look(SLEEP_X + 2, FACE, *GLYPH)
    # the Hall of Sleepers: two ranks of biers, niches and cold lamps on the north wall
    for y in (16, 21):
        for x in range(10, 32, 3):
            f.deco(cs2("elven_bier", 1, 2), x, y)
    for x in (15, 19, 30):
        f.wall(cs2("grave_niches", 1, 2), x, 12)
    for x in (17, 22):
        sconce(f, x, 13, False)
    f.look(20, 13, "The names of the sleepers are cut along the wall in a long silver line.",
           "Many are worn away. The newest is only two hundred years old.")
    for x, y in ((8, 19), (32, 23)):
        f.deco(cs2("grave_goods"), x, y)
    # the lamp-wrights' vault (behind its seam): their tools and two chests
    f.deco(cs2("grave_goods"), 12, 7)
    f.look(10, 5, "Moulds for lamp glass hang on the wall, and a row of silver cages never filled.",
           "The lamp-wrights of Elfheim were laid here among their work.")
    # the passage north: a dog-leg to the stair room
    place(f, "bone_pile", 28, 7)
    f.look(25, 5, "The passage climbs and turns. Cold air rises from somewhere ahead.",
           "Scratches on the floor run toward the hall, as if something was dragged.")
    # the low gallery south of the hall (open): more niches, the bones of those who had no bier
    for x in (12, 16, 24, 28):
        f.wall(cs2("grave_niches", 1, 2), x, 27)
    for x, y in ((11, 32), (22, 31), (29, 30)):
        place(f, "bone_pile", x, y)
    f.look(18, 28, "A low gallery of niches for the barrow's servants and guards.",
           "Their cups are plain clay, not silver.")
    # the side crypt (open)
    f.deco(cs2("elven_sarcophagus", 1, 2), 3, 18)
    place(f, "skull", 6, 21)
    f.look(4, 17, "A harp is carved over this little crypt, and under it a line of verse.",
           "\"Sing them home, and they will sleep.\"")
    f.npcs += [chest(N, "vault_west", 9, 8), chest(N, "vault_east", 15, 9), chest(N, "side_crypt", 2, 22)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [37, 22], "from_b3": [41, 5], "vault": [12, 8], "passage": [26, 8]}
    print(f.write_floor("The Royal Barrow B2: the Hall of Sleepers; the vault seam and the sleepers' seam.\n" + NOTE,
                        ents, table=BARROW_B2, roots=["vault", "passage"], extra={"dark": dark()}))


if __name__ == "__main__":
    main()
