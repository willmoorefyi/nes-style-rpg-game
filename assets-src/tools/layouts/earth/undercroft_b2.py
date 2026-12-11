"""The Melmond Undercroft B2, the Plague Crypt (docs/CLASSIC_SITES_PLAN.md 7.1 site 10, cs10; band B4) ->
assets-src/maps/ert-undercroft-b2.yaml.

  python3 -I assets-src/tools/layouts/earth/undercroft_b2.py && python3 -I assets-src/tools/build_map.py ert-undercroft-b2

Melmond's old plague crypt, where the town laid its dead two hundred years ago. Four fonts in a chain push the rot
mist back step by step: font 2 in the entry hall clears both bone aisles; font 3 at the west aisle's end clears the
way down to the rot hall; font 4 there clears the last bank before the sanctum's arch, where the Plague Magus brews
the mist (design sheet ~/temp/ff-game/cs3/design/site_10.md 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import CROFT_B2, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from undercroft_common import N, font  # noqa: E402

NOTE = ("Concept: Melmond's plague crypt, fed by the town spring through four fonts that kept the rot down; the spring "
        "failed with the earth crystal, and an apothecary went down to drink the rot rather than cure it.\n"
        "Distinct: the entry hall's font with its two gutters; two bone aisles of burial shelves; the sextons' ossuary "
        "and their ledger; the rot hall's crusted floor; the sanctum of alembics where the mist is brewed.\n"
        "Topology: the stair from B1 -> the entry hall (font 2 clears both aisles) -> the west aisle (font 3) -> the rot "
        "hall (font 4) -> the sanctum's arch (the Plague Magus) -> the sanctum; the east aisle and the ossuary off the way.")
W, H = 48, 38
BOSS = (33, 29)                 # playtest fix 4 (CS-L162): one step past the arch, so the arch is its approach


def build() -> tuple[SiteFloor, list[dict]]:
    f = SiteFloor(N, "ert-undercroft-b2", "The Undercroft B2", W, H, script="earth/undercroft_b2.py", place="undercroft",
                  exit_to=("melmond", "melmond_undercroft_a"))
    g = f.g
    for r in ((16, 3, 31, 8),                                  # the entry hall
              (15, 6, 15, 7), (4, 6, 14, 13),                  # bank 2W's arch, the west aisle
              (32, 6, 32, 7), (33, 6, 43, 13),                 # bank 2E's arch, the east aisle
              (23, 9, 24, 10), (19, 11, 28, 15),               # the ossuary
              (5, 14, 6, 19), (4, 20, 38, 24),                 # the way down (bank 3), the rot hall
              (33, 25, 34, 27), (33, 28, 33, 28), (26, 29, 40, 34)):   # bank 4's passage, the arch, the sanctum
        g.carve(*r, "-")
    g.carve(12, 21, 30, 23, "_")                               # the rot crust
    g.carve(20, 12, 27, 14, "_")
    g.faces(2)
    f.stairs_up(18, 1, "ert-undercroft-b1", "from_b2")
    mist: list[dict] = []
    font(f, 2, 25, 1, gutter=[(25, 3), (25, 4), (25, 5)] + [(x, 6) for x in range(15, 33)],
         banks=[(15, 6, 15, 7), (32, 6, 32, 7)], mist=mist)
    font(f, 3, 5, 4, gutter=[(5, y) for y in range(6, 19)], banks=[(5, 17, 6, 18)], mist=mist)
    font(f, 4, 33, 18, gutter=[(33, y) for y in range(20, 27)], banks=[(33, 25, 34, 26)], mist=mist)
    place(f, "candelabra", 28, 3)                              # the entry hall's hint, by font 2
    f.look(28, 4, "A bronze plaque under the candles: FONT OF THE SPRING. KEEP IT RUNNING.",
           "Gutters run from the font to the aisles, where the mist is thickest.")
    for x in (8, 11):
        f.deco(cs3("burial_shelves", 2, 2), x, 4, on_wall=True)
    for x in (35, 38, 41):
        f.deco(cs3("burial_shelves", 2, 2), x, 4, on_wall=True)
    f.deco(cs3("ossuary_pit", 2, 2), 22, 12, behind_rows=0)
    f.deco(cs3("sexton_desk", 2, 1), 25, 14, behind_rows=0)
    f.look(27, 14, "A sexton's ledger of the old plague. The last page:", "\"The spring runs again. Praise the fonts.\"")
    f.boss(*BOSS, ["plague_magus", "ghoul", "ghoul"], "The Plague Magus rises from his alembics!")
    f.deco(cs3("alembic_table", 2, 1), 29, 30, behind_rows=0)
    f.look(31, 30, "A notebook beside the stills, in a neat apothecary's hand:",
           "\"It is not a sickness. It is the earth itself, rotting. I can drink it.\"")
    place(f, "barrels", 37, 32)
    place(f, "candelabra", 27, 32)
    place(f, "stone_coffin", 9, 9)
    place(f, "sealed_coffin", 38, 9)
    place(f, "skull", 20, 22)
    f.npcs += [chest(N, "west_aisle", 13, 12), chest(N, "east_aisle", 43, 12), chest(N, "rot_hall_west", 4, 24),
               chest(N, "rot_hall_east", 38, 21, last=True), chest(N, "sanctum", 39, 33, boss=True)]
    return f, mist


def main() -> None:
    f, mist = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [18, 3], "cs10_anchor_warlock": [30, 31], "r_west": [10, 9], "r_east": [37, 9], "r_hall": [20, 21]}
    print(f.write_floor("The Undercroft B2: the plague crypt, its fonts and the sanctum.\n" + NOTE, ents,
                        table=CROFT_B2, roots=["r_west", "r_east", "r_hall", "cs10_anchor_warlock"], backdrop="temple",
                        extra={"mist": mist}))


if __name__ == "__main__":
    main()
