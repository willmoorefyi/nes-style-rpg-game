"""The Roc's Eyrie B1, the Great Nest (docs/CLASSIC_SITES_PLAN.md 7.1 site 17, cs17; band B5) ->
assets-src/maps/ord-roc-eyrie-b1.yaml.

  python3 -I assets-src/tools/layouts/ordeal/eyrie_b1.py && python3 -I assets-src/tools/build_map.py ord-roc-eyrie-b1

Cracking nest floors (M9; design sheet ~/temp/ff-game/cs5/design/site_17.md 3; playtest fix 4, CS-L181: the user's
round 4 found the old six split sticks pointless, "you can walk over every space without impact ... which you never
_have_ to do"): the roc's great nest is woven over a deep cavern, and the one way on is its stick bridge over the
chasm towards the clutch's island, rotten through. Its second stick gives way under the party at once (the view
shakes) and drops it to B2's roost, where the wyvern king waits before the only way back up. The bridge stays broken
(`CS17_BRIDGE_BROKEN`, its cell drawn as the gaping hole, which drops the party again), and the island, the roc's own clutch, is a lure seen across the gap.
The warning post at the bridge's foot and the druid's note say what the bridge does.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import EYRIE_1, OUT, chest, crack_once, cs5, extra, floor, table_lines  # noqa: E402

N = 17
DROP = ("ord-roc-eyrie-b2", "heap")
NOTE = ("Concept: a cave high in the Ordeal range where a roc nests; its nest of whole trees is woven over the cavern "
        "where the wyverns roost.\n"
        "Distinct: straw-gold woven sticks over a black chasm; bones and roc feathers caught in the rim; split sticks "
        "sagging; the druid's cairn and the beastmaster's warning post.\n"
        "Topology: the door -> the mouth hall (a chest) -> the druid's grotto (a chest) | the stair cave (down to the "
        "galleries) | the great nest (a perch chest) -> the rotten bridge (it gives way, CS-L181) -> B2's roost. The "
        "clutch's island beyond is never reached.")
W, H = 48, 38
BRIDGE = [(33, 12), (33, 13)]                                  # its far stick (the second step out) gives way
ISLAND = [(x, y) for y in range(5, 12) for x in range(30, 39)]   # the clutch's island: seen, never reached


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
    for c in BRIDGE:                                           # the rotten stick bridge (CS-L181)
        g.set(*c, "_")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "ord_eyrie"} for x in (23, 24)]
    crack_once(f, "cs17_bridge", BRIDGE[0], DROP, "CS17_BRIDGE_BROKEN",
               ["Crack! The rotten sticks give way under you,", "and you plunge through the nest into the dark!"])
    f.deco(cs5("warning_post", 1, 2), 31, 14)
    f.look(31, 15, "A beastmaster's post at the bridge's foot: a foot on rotten sticks, and a figure falling.",
           "Carved under it: \"THE BRIDGE TAKES YOU DOWN TO THE KING. NO ONE CLIMBS OUT BUT PAST HIM.\"")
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
           "\"The nest holds where its sticks are whole. Its bridge is rotten: it drops you to the roost, and the "
           "roots out of it climb from the wyvern king's den. Go ready. - Ailm\"")
    f.deco(cs5("moss_rock"), 3, 30)
    f.deco(cs5("feather_nest"), 45, 22)
    f.stairs_down(40, 25, "ord-roc-eyrie-b2", "arrival")
    f.npcs += [chest(N, "mouth", 32, 30), chest(N, "grotto", 4, 23), chest(N, "perch", 9, 7)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [23, 32], "from_b2": [41, 24], "ledge": [9, 18], "cs17_anchor_druid": [7, 24]}
    print(f.write_floor("The Roc's Eyrie B1: the mouth hall, the druid's grotto and the great nest.\n" + NOTE, ents,
                        table=EYRIE_1, roots=["from_b2", "ledge"], backdrop="cave",
                        extra=extra(f, {"unreachable_ok": [list(c) for c in ISLAND]})))


if __name__ == "__main__":
    main()
