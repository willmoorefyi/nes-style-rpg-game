"""The Roc's Eyrie B1, the Great Nest (docs/CLASSIC_SITES_PLAN.md 7.1 site 17, cs17; band B5) ->
assets-src/maps/ord-roc-eyrie-b1.yaml.

  python3 -I assets-src/tools/layouts/ordeal/eyrie_b1.py && python3 -I assets-src/tools/build_map.py ord-roc-eyrie-b1

Cracking nest floors (M9; design sheet ~/temp/ff-game/cs5/design/site_17.md 3): the roc's great nest is woven over a
deep cavern. Six of its sticks are split: the first step on one makes it creak and gape (its split tile shows), a
second step on the same one drops the party through to the roost below (B2's stick heap), from which a root ladder
climbs back to the nest's south-west ledge. The clutch's island stands in a chasm, reached over two split bridges of
two cells each: in over one, out over the other, and the floor holds; back over the same one, and it does not. The
roost (the boss) is reached only through the floor: the warning post by the nest's centre split shows how.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import EYRIE_1, OUT, chest, crack, cs5, extra, floor, table_lines  # noqa: E402

N = 17
DROP = ("ord-roc-eyrie-b2", "heap")
NOTE = ("Concept: a cave high in the Ordeal range where a roc nests; its nest of whole trees is woven over the cavern "
        "where the wyverns roost.\n"
        "Distinct: straw-gold woven sticks over a black chasm; bones and roc feathers caught in the rim; split sticks "
        "sagging; the druid's cairn and the beastmaster's warning post.\n"
        "Topology: the door -> the mouth hall (a chest) -> the druid's grotto (a chest) | the stair cave (down to the "
        "galleries) | the great nest (a perch chest; the centre split; the clutch's island over two split bridges, a "
        "chest) -> through a split -> B2's roost.")
W, H = 48, 38


def build():
    f = floor(N, "ord-roc-eyrie-b1", "The Roc's Eyrie B1", W, H, "ordeal/eyrie_b1.py", "eyrie", (OUT, "ord_eyrie"))
    g = f.g
    for r in ((14, 24, 33, 31),                                # the mouth hall
              (23, 32, 24, H - 1),                             # the way in from the door
              (11, 27, 13, 28), (3, 22, 10, 31),               # the druid's grotto and its passage
              (34, 27, 36, 28), (37, 22, 45, 31),              # the stair cave and its passage
              (23, 20, 24, 23)):                               # the climb to the nest
        g.carve(*r, "-")
    g.carve(8, 4, 39, 19, "_")                                 # the great nest, woven floor
    g.carve(28, 4, 39, 13, "≈")                                # the chasm round the clutch's island
    g.carve(30, 5, 38, 11, "_")                                # the clutch's island
    for c in ((28, 7), (29, 7), (33, 12), (33, 13)):           # the two split bridges
        g.set(*c, "_")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "ord_eyrie"} for x in (23, 24)]
    crack(f, "cs17_nest", [(18, 10), (19, 10), (28, 7), (29, 7), (33, 12), (33, 13)], DROP, "CS17_CRACK")
    f.deco(cs5("warning_post", 1, 2), 17, 8)
    f.look(17, 9, "A beastmaster's post: a foot on split sticks, a foot on them again, and a figure falling.",
           "Carved under it: \"ONCE, AND THEY GROAN. TWICE, AND YOU ARE THE WYVERNS' SUPPER.\"")
    # the nest: its rim, its bones and feathers
    for x, y in ((8, 4), (14, 4), (20, 4)):
        f.deco(cs5("great_nest_rim", 3, 2), x, y)
    f.deco(cs5("roc_feather", 2, 1), 12, 15)
    f.deco(cs5("bone_pile"), 25, 17)
    f.deco(cs5("wyvern_skull", 2, 1), 33, 17)
    f.deco(cs5("perch_branch", 2, 2), 37, 15)
    f.deco(cs5("moss_rock"), 26, 9)
    f.deco(cs5("egg_clutch"), 34, 6)
    f.deco(cs5("roc_feather", 2, 1), 31, 10)
    # the mouth hall, the grotto, the stair cave
    f.deco(cs5("moss_rock"), 14, 24)
    f.deco(cs5("bone_pile"), 33, 24)
    f.deco(cs5("druid_cairn", 1, 2), 6, 22)
    f.look(6, 23, "A druid's cairn, an oak leaf carved on its biggest stone. A note is wedged under it:",
           "\"The roc's nest holds where its sticks are whole. Mind the split ones. - Ailm\"")
    f.deco(cs5("moss_rock"), 3, 30)
    f.deco(cs5("feather_nest"), 45, 22)
    f.stairs_down(40, 25, "ord-roc-eyrie-b2", "arrival")
    f.npcs += [chest(N, "mouth", 32, 30), chest(N, "grotto", 4, 23), chest(N, "perch", 9, 7),
               chest(N, "clutch", 37, 6)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [23, 32], "from_b2": [41, 24], "ledge": [9, 18], "cs17_anchor_druid": [7, 24]}
    print(f.write_floor("The Roc's Eyrie B1: the mouth hall, the druid's grotto and the great nest.\n" + NOTE, ents,
                        table=EYRIE_1, roots=["from_b2", "ledge"], backdrop="cave", extra=extra(f)))


if __name__ == "__main__":
    main()
