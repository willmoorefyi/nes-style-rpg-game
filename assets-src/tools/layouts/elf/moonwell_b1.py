"""The Moonwell Circle B1, the well cave (docs/CLASSIC_SITES_PLAN.md 7.1 site 6, cs06; band B2, S4-S6) ->
assets-src/maps/elf-moonwell-b1.yaml.

  python3 -I assets-src/tools/layouts/elf/moonwell_b1.py && python3 -I assets-src/tools/build_map.py elf-moonwell-b1

Under the drained well (`CS06_WELL`, set by the Moon Ring's five moon steps) a spiral ledge winds down the cavern wall,
past a drip grotto and a ledge cave, to the moon cavern: a still lake with an island and the moon pool. Stepping
stones cross to the island; on the last of them the Moon Sentinel wakes with two gargoyles.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_elf_common import OUT, WELL_CAVE, SiteFloor, chest, cs2, place, table_lines  # noqa: E402

N = 6
NOTE = ("Concept: the cave under the Moonwell, where the grove circle went down to drink at the moon pool, kept by "
        "the stone sentinels they carved and who no longer remember them.\n"
        "Distinct: a spiral ledge under the well's mouth with moonlight falling down it; a dripping grotto and a ledge "
        "cave off the ledge; a still black lake with stepping stones to an island and its glowing moon pool.\n"
        "Topology: the well's steps (from the Moon Ring, open while CS06_WELL) -> the ledge (the grotto east, the "
        "ledge cave west) -> the lake shore -> the stepping stones (the boss) -> the island (the boss chest, the pool).")
W, H = 36, 28
BOSS = (16, 18)


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-moonwell-b1", "The Moonwell Circle B1", W, H, script="elf/moonwell_b1.py", place="well_cave",
                  exit_to=(OUT, "elf_moonwell"))
    g = f.g
    # CS-2 fix2 (L23, L25): every wall between two floors is three rows (a wall top over a 2-row face) and no wall top
    # stands loose in a floor: the shaft room reaches down to the ledge cave's door, one passage drops to the lake
    for r in ((14, 4, 20, 8), (21, 6, 27, 6), (28, 4, 33, 9), (8, 6, 12, 10), (13, 8, 13, 8), (17, 9, 18, 14),
              (5, 15, 31, 25)):
        g.carve(*r, "-")
    g.rect(5, 17, 31, 25, "≈")                                # the still lake
    for x0, y0, x1, y1 in ((12, 19, 23, 24), (11, 21, 11, 23), (24, 20, 24, 22)):
        g.rect(x0, y0, x1, y1, "-")                           # the island
    g.rect(16, 17, 16, 18, "_")                               # the stepping stones
    for x, y in ((5, 25), (31, 25)):
        g.set(x, y, "W")                                      # the lake's rocky ends (in the water, under the wall)
    for x, y in ((29, 8), (9, 9), (20, 15)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(16, 2, "elf-moonwell", "well")
    f.deco(cs2("moon_pool", 2, 2), 17, 21)
    for x, y in ((30, 5), (6, 16), (26, 16), (15, 6)):
        place(f, "crystal_cluster", x, y)
    for x, y in ((33, 6), (9, 6), (5, 15), (31, 15)):         # the lake hall's corner rocks are stalagmites (L25)
        place(f, "stalagmite", x, y)
    for x, y in ((12, 22), (22, 20)):
        place(f, "mushrooms_glow", x, y)
    f.boss(*BOSS, ["moon_sentinel", "gargoyle", "gargoyle"], "The Moon Sentinel unfolds its wings above the pool!")
    f.look(15, 17, "Stepping stones cross the lake to an island. Something stone-grey crouches at the far end.",
           "The water round them is black and very still.")
    f.look(17, 4, "Moonlight falls down the well's shaft from far above, though it is day outside.",
           "Steps of pale stone climb the shaft's side to the Moon Ring.")
    f.look(31, 4, "Water drips from the grotto's roof into a hundred small cups of stone.",
           "Each drop rings like a tiny bell.")
    f.look(10, 6, "A ledge cave, dry and quiet. Old cushions of moss lie where someone once sat to watch the lake.",
           "From here the pool on the island glows like a fallen moon.")
    f.look(18, 23, "Moss grows thick round the pool, starred with small white flowers.",
           "Footprints have worn a ring in it, round and round the water.")
    f.npcs += [chest(N, "drip_grotto", 31, 7), chest(N, "ledge_cave", 10, 9, last=True),
               chest(N, "moon_pool", 21, 21, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [16, 4], "island": [16, 20], "cs06_anchor_shaman": [17, 23]}
    print(f.write_floor("The Moonwell Circle B1: the well cave, the lake and the moon pool.\n" + NOTE, ents,
                        table=WELL_CAVE, roots=["island"], backdrop="cave"))


if __name__ == "__main__":
    main()
