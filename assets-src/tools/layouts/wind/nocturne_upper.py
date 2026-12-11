"""Castle Nocturne 4F-6F (docs/CLASSIC_SITES_PLAN.md 7.1 site 25, cs25; band B7) ->
assets-src/maps/wnd-nocturne-4f.yaml, -5f.yaml, -6f.yaml.

  python3 -I assets-src/tools/layouts/wind/nocturne_upper.py && python3 -I assets-src/tools/build_map.py wnd-nocturne-4f

Design sheet ~/temp/ff-game/cs7/design/site_25.md 5. 4F, the second mirror hall: both mirrors open the moon door
(`CS25_MOON_B`) to the stair up (three chests). 5F, the chapel: the stair foot -> the nave of coffins and candelabras
-> the rose altar (two chests; the necromancer's floor) -> the stair up. 6F, the throne: the stair head -> the moon
hall under its window -> Lord Nocturne on his throne of blood-red stone with two bloodbones (the boss chest).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import NOCT_2, chest, cs7, extra, floor, table_lines  # noqa: E402
from nocturne_common import EXIT, N, NOTE, mirror_floor  # noqa: E402
from sites.site_span import depth, pit, span  # noqa: E402

SCRIPT = "wind/nocturne_upper.py"
W, H = 48, 40


def f4():
    f = floor(N, "wnd-nocturne-4f", "Castle Nocturne, the second mirror hall", W, H, SCRIPT, "nocturne", EXIT)
    ents = mirror_floor(f, ("CS25_MIRROR_B1", "CS25_MIRROR_B2"), "CS25_MOON_B", ("wnd-nocturne-5f", "arrival"),
                        ("wnd-nocturne-3f", "from_4f"))
    chests = [chest(N, "mirror_b_west", 6, 15), chest(N, "mirror_b_east", 41, 15), chest(N, "landing_b", 33, 7)]
    return f, {**ents, "from_5f": ents.pop("from_up")}, chests


def f5():
    f = floor(N, "wnd-nocturne-5f", "Castle Nocturne, the chapel", W, H, SCRIPT, "nocturne", EXIT)
    g = f.g
    for r in ((18, 30, 29, 36), (23, 26, 24, 29),              # the stair foot
              (8, 6, 39, 25)):                                 # the nave
        g.carve(*r, "-")
    g.carve(22, 9, 25, 25, "_")                                # the aisle's crimson carpet
    g.faces(2)
    f.stairs_down(20, 33, "wnd-nocturne-4f", "from_5f")
    for y in (12, 17):
        for x in (11, 15, 32, 36):
            f.deco(cs7("coffin", 1, 2), x, y)
    for x, y in ((9, 7), (38, 7), (9, 23), (38, 23)):
        f.deco(cs7("candelabra", 1, 2), x, y)
    f.deco(cs7("rose_altar", 2, 1), 23, 8)
    f.look(23, 8, "An altar heaped with black roses, fresh, though nothing grows on this isle.",
           "A prayer is cut in it: \"MOON, KEEP OUR LORD. BLOOD, KEEP HIS MOON.\"")
    for x in (16, 31):
        f.deco(cs7("moon_window", 1, 2), x, 4, on_wall=True)
    f.stairs_up(36, 4, "wnd-nocturne-6f", "arrival")
    chests = [chest(N, "nave_west", 8, 24), chest(N, "altar", 26, 7)]
    return f, {"arrival": [22, 32], "from_6f": [36, 6], "cs25_anchor_necromancer": [13, 15]}, chests


def f6():
    f = floor(N, "wnd-nocturne-6f", "Castle Nocturne, the throne", W, H, SCRIPT, "nocturne", EXIT)
    g = f.g
    for r in ((30, 32, 41, 38),                                # the stair head
              (6, 6, 41, 25)):                                 # the moon hall
        g.carve(*r, "-")
    g.carve(20, 9, 27, 25, "_")
    pit(f, 35, 26, 31, 5, 5, kind="void", seed=2506)          # the drop under the rose gallery (CS-L163, CS-L164)
    g.faces(2)
    boss = span(f, "gallery_runner", 35, 26, 31, "south")
    f.stairs_down(32, 35, "wnd-nocturne-5f", "from_6f")
    f.deco(cs7("blood_throne", 2, 2), 23, 7)
    f.look(23, 8, "A throne of blood-red stone under the moon window. A goblet stands on its arm, still wet.")
    f.deco(cs7("moon_window", 1, 2), 23, 4, on_wall=True)
    f.deco(cs7("moon_window", 1, 2), 24, 4, on_wall=True)
    for x in (10, 37):
        f.deco(cs7("portrait", 1, 2), x, 4, on_wall=True)
    for x, y in ((8, 10), (39, 10), (8, 20), (39, 20)):
        f.deco(cs7("knight_armour", 1, 2), x, y)
    f.deco(cs7("fallen_chandelier", 2, 2), 13, 15)
    f.boss(*boss, ["lord_nocturne", "bloodbones", "bloodbones"],
           "In the narrow gallery the candles gutter. A shape in a red cloak blocks the way, smiling: Lord Nocturne!")
    chests = [chest(N, "hall_west", 6, 24, last=True), chest(N, "throne", 26, 7, boss=True)]
    return f, {"arrival": [34, 33]}, chests


def main() -> None:
    for build, head in ((f4, "Castle Nocturne 4F: the second mirror hall.\n"), (f5, "Castle Nocturne 5F: the chapel.\n"),
                        (f6, "Castle Nocturne 6F: the throne.\n")):
        f, ents, chests = build()
        f.npcs += chests
        print(table_lines(chests))
        print(f.write_floor(head + NOTE, ents, table=NOCT_2, backdrop="abandoned_castle",
                           extra=extra(f, {"depth": depth(f, "nocturne_far", "nocturne_mid")} if build is f6 else None)))


if __name__ == "__main__":
    main()
