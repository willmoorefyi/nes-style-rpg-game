"""Smugglers' Cove B2 (docs/CLASSIC_SITES_PLAN.md 7.1 site 3, cs03; band B1) -> assets-src/maps/a1-cove-b2.yaml.

  python3 -I assets-src/tools/layouts/a1/cove_b2.py && python3 -I assets-src/tools/build_map.py a1-cove-b2

The deserters' dock: a black channel through the cave with one plank bridge, held by Bikke's runaway mate and two of
his crew. Their camp and plunder lie on the far bank, and a cage stands empty there.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import COVE, OUT, SiteFloor, art, chest, place, table_lines  # noqa: E402

N = 3
NOTE = ("Concept: the deserters' hidden dock, where men who ran from Captain Bikke with a share of his plunder wait "
        "for a ship that will never come.\n"
        "Distinct: a black channel across the cave with a single plank bridge, held by the deserters; their camp of "
        "crates and a cold fire on the far bank; an empty cage.\n"
        "Topology: B2 (the stair from B1) -> the landing -> the north bank -> the bridge (the boss) -> the south bank "
        "(the camp, the boss chest).")
W, H = 40, 30
BRIDGE_X = 18


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-cove-b2", "Smugglers' Cove B2", W, H, script="a1/cove_b2.py", place="sea_cave",
                  exit_to=(OUT, "a1_cove"))
    g = f.g
    for r in ((12, 5, 23, 10), (17, 11, 18, 12), (3, 13, 36, 26)):
        g.carve(*r, "-")
    g.rect(3, 17, 36, 20, "≈")
    g.rect(BRIDGE_X, 17, BRIDGE_X, 20, "=")
    for x, y in ((4, 15), (33, 14), (9, 25), (27, 24)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(17, 3, "a1-cove-b1", "from_b2")
    for (x, y), what in (((30, 22), "smuggler_crates"), ((31, 22), "rum_keg"), ((32, 23), "smuggler_crates"),
                         ((24, 24), "fishing_net_coil")):
        f.deco(art(what), x, y)                    # CS-1 art: the deserters' plunder
    place(f, "cage_floor", 5, 24)
    place(f, "barrel_tipped", 22, 23)
    place(f, "wall_torch", 14, 3)
    place(f, "wall_torch", 21, 3)
    f.boss(BRIDGE_X, 17, ["deserter_mate", "pirate", "pirate"],
           "Bikke's runaway first mate, the Deserter Mate, steps onto the planks with his boarding axe. \"Bikke sent you, did he? Then Bikke can have you back in pieces!\"")
    f.look(BRIDGE_X - 1, 16, "The bridge is one plank wide. Whoever holds the far end holds the cave.",
           "Notches are cut in the post beside it, one for every day of waiting.")
    f.look(5, 23, "An iron cage, its door hanging open. A scrap of bright silk is caught in the bars.",
           "Whoever was kept here is gone. The silk smells of jasmine.")
    f.look(20, 25, "A cold fire ringed with stones. The deserters' last meal was fish, by the bones.",
           "A tally of shares is scratched in the rock beside it. Every name but one is crossed out.")
    f.npcs += [chest(N, "north_bank", 4, 14, last=True), chest(N, "plunder", 35, 25, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [17, 5], "south_bank": [18, 23], "cs03_anchor_dancer": [6, 24], "cs03_anchor_chest_scroll": [34, 25]}
    print(f.write_floor("Smugglers' Cove B2: the deserters' dock.\n" + NOTE, ents, table=COVE, roots=["south_bank"],
                        backdrop="shoreline"))


if __name__ == "__main__":
    main()
