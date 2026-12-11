"""The Roc's Eyrie B2, the Roost (docs/CLASSIC_SITES_PLAN.md 7.1 site 17, cs17; band B5) ->
assets-src/maps/ord-roc-eyrie-b2.yaml.

  python3 -I assets-src/tools/layouts/ordeal/eyrie_b2.py && python3 -I assets-src/tools/build_map.py ord-roc-eyrie-b2

Under the nest (design sheet ~/temp/ff-game/cs5/design/site_17.md 3, 4): the stair from B1's stair cave comes down
into the lower galleries (two chests), which do not reach the roost. The roost is where the nest's rotten bridge drops
the party, onto the heap of sticks and straw fallen through over the years. The wyvern king, Old Talon, guards the den
at the roost's west end: the beastmaster who came for it, the roost's hoard, the king's clutch, and (playtest fix 4,
CS-L181) the root ladder that is the pit's only way out, back up to the nest's south-west ledge.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import EYRIE_2, OUT, chest, cs5, extra, floor, table_lines  # noqa: E402

N = 17
BOSS = (6, 8)                   # playtest fix 4 (CS-L162): inside the den, the mouth its approach
NOTE = ("Concept: the cavern under the roc's nest, where wyverns roost on what falls through it.\n"
        "Distinct: grey cave rock; the heap of fallen sticks under a ragged hole in the woven ceiling; old roots "
        "hanging down to it; the den's bones and the beastmaster's remains.\n"
        "Topology: the stair foot -> the lower galleries (two chests; the stair up). Through the nest -> the heap -> "
        "the roost (a chest) -> Old Talon at the den's mouth -> the den (the hoard, the clutch, the root ladder up "
        "to the nest: CS-L181).")
W, H = 44, 36


def build():
    f = floor(N, "ord-roc-eyrie-b2", "The Roc's Eyrie B2", W, H, "ordeal/eyrie_b2.py", "eyrie", (OUT, "ord_eyrie"))
    g = f.g
    for r in ((8, 3, 26, 17),                                  # the roost
              (6, 8, 7, 8), (2, 4, 5, 12),                     # the den's mouth and the den
              (18, 22, 27, 30), (28, 26, 29, 27),              # the west gallery and its passage
              (30, 22, 41, 31)):                               # the stair gallery
        g.carve(*r, "-")
    g.carve(10, 5, 16, 11, "_")                                # the fallen nest floor under the hole
    g.faces(2)
    f.stairs_up(34, 20, "ord-roc-eyrie-b1", "from_b2")
    f.deco(cs5("stick_heap", 2, 2), 12, 7)
    f.look(13, 9, "A heap of fallen sticks, straw and feathers, soft enough to land on.",
           "High above, light shows through a ragged hole in the woven ceiling.")
    # CS-L181: the root ladder up to the nest's south-west ledge, at the back of the den (the pit's only way out)
    f.deco(cs5("root_ladder", 1, 2), 4, 2, on_wall=True, walkable_rows=[1])
    f.transitions += [{"x": 4, "y": 3, "targetMap": "ord-roc-eyrie-b1", "targetEntrance": "ledge"}]
    f.look(3, 3, "Old roots hang down the rock at the back of the den, knotted into handholds.",
           "They climb to a ledge of the nest above: the way the wyvern king's prey never took.")
    # the roost and the den
    f.deco(cs5("perch_branch", 2, 2), 23, 12)
    f.deco(cs5("wyvern_skull", 2, 1), 9, 15)
    f.deco(cs5("bone_pile"), 25, 4)
    f.deco(cs5("roc_feather", 2, 1), 18, 16)
    f.deco(cs5("beastmaster_remains", 2, 1), 2, 11)
    f.look(4, 12, "A beastmaster in a torn fur cloak, his whip coiled by his hand. Scratched in the rock beside him:",
           "\"Came for the king's egg. Found the king.\"")
    f.deco(cs5("bone_pile"), 5, 4)
    # the galleries
    f.deco(cs5("moss_rock"), 18, 22)
    f.deco(cs5("druid_cairn", 1, 2), 27, 22)
    f.look(27, 23, "A small cairn, an oak leaf on its top stone.", "\"The stair goes up; the roost is reached from above.\"")
    f.deco(cs5("feather_nest"), 41, 31)
    f.boss(*BOSS, ["old_talon", "manticore", "manticore"],
           "Out of the den's dark comes a wyvern twice the size of any other, its crest torn: Old Talon!")
    f.npcs += [chest(N, "gallery_west", 19, 29), chest(N, "gallery_east", 40, 23),
               chest(N, "clutch", 5, 7),                       # CS-L181: the clutch, moved from B1's island
               chest(N, "roost", 25, 16, last=True), chest(N, "den", 3, 5, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [35, 22], "heap": [14, 8], "cs17_anchor_beastmaster": [3, 10]}
    print(f.write_floor("The Roc's Eyrie B2: the lower galleries, the roost and the den.\n" + NOTE, ents,
                        table=EYRIE_2, roots=["heap"], backdrop="cave", extra=extra(f)))


if __name__ == "__main__":
    main()
