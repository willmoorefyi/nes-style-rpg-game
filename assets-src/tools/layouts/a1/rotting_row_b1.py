"""Rotting Row B1, the hidden cellar (docs/CLASSIC_SITES_PLAN.md 7.1 site 2, cs02; band B1) ->
assets-src/maps/a1-rotting-row-b1.yaml.

  python3 -I assets-src/tools/layouts/a1/rotting_row_b1.py && python3 -I assets-src/tools/build_map.py a1-rotting-row-b1

The cellar under the fever house: two storerooms and a long low hall with a black altar, where a wight keeps the
alcove behind it. In Remix the hall is the Coven's (atlas 3.2); Classic leaves it empty but for the dead.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import CRYPT, ROW_B1, SiteFloor, chest, place, table_lines  # noqa: E402

N = 2
NOTE = ("Concept: the cellar the merchant dug under his house to hide what he traded in, later used by whoever "
        "came after him for something worse.\n"
        "Distinct: a low hall round a black altar with candle stubs; an alcove behind it reached through one gap; two "
        "storerooms of rotten crates.\n"
        "Topology: the stair from the house -> the arrival room -> the west and east storerooms (dead ends) and the "
        "hall -> the gap (the boss) -> the alcove (the boss chest).")
W, H = 36, 28


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-rotting-row-b1", "Rotting Row Cellar", W, H, script="a1/rotting_row_b1.py", mats=CRYPT,
                  exit_to=("pravoka", "pravoka_row"))
    g = f.g
    for x0, y0, x1, y1 in ((14, 5, 21, 10), (17, 11, 18, 14), (6, 15, 29, 22), (2, 5, 8, 11), (9, 8, 13, 8),
                           (25, 5, 32, 11), (22, 8, 24, 8), (14, 25, 21, 26), (17, 23, 17, 24)):
        g.carve(x0, y0, x1, y1, "-")
    for x, y in ((3, 6), (31, 10), (8, 21), (27, 16)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(17, 3, "a1-rotting-row", "from_b1")
    f.deco([["altar_l", "altar_r"]], 17, 19, style="stone")
    for x, y in ((3, 10), (7, 6), (26, 6), (30, 6)):
        place(f, "barrels" if x % 2 else "barrel_tipped", x, y)
    place(f, "candelabra", 14, 18)
    place(f, "candelabra", 21, 18)
    place(f, "wall_chains", 10, 13)
    place(f, "cobweb", 28, 13)
    f.boss(17, 23, ["fever_wight", "skeleton", "skeleton"],
           "A cold draught snuffs the candles. The merchant who brought the fever home steps out of the alcove: the Fever Wight.")
    f.look(17, 19, "A black stone altar, ringed with candle stubs and old wax.", "Signs are scratched round its base. You cannot read them, and are glad.")
    f.look(5, 4, "Crates of rotten cloth, branded with the merchant's mark.", "The fever came in with the cloth, the town says.")
    f.look(29, 4, "Shelves of empty jars, every stopper pulled.", "A smell of vinegar and something sweeter hangs about them.")
    f.npcs += [chest(N, "store_west", 2, 9), chest(N, "store_east", 32, 7, last=True),
               chest(N, "alcove", 20, 26, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [17, 5], "alcove": [15, 26], "cs02_anchor_warlock": [12, 20]}
    print(f.write_floor("Rotting Row B1: the hidden cellar under the fever house.\n" + NOTE, ents, table=ROW_B1,
                        roots=["alcove"]))


if __name__ == "__main__":
    main()
