"""The Hidden Lagoon's grottos B1 and B2 (docs/CLASSIC_SITES_PLAN.md 7.1 site 21, cs21; band B6) ->
assets-src/maps/wat-lagoon-grotto-b1.yaml, wat-lagoon-grotto-b2.yaml.

  python3 -I assets-src/tools/layouts/water/lagoon_grotto.py && python3 -I assets-src/tools/build_map.py wat-lagoon-grotto-b1

Sea caves under the cliff (design sheet ~/temp/ff-game/cs6/design/site_21.md 4): no mechanic, the sahagin's runs.
B1: the stair foot -> a pool hall behind a kelp curtain -> the net cave (a chest) and the long run east -> the stair
down. B2: the stair foot -> the drip gallery -> the sunken nave (a chest) -> the coral stair down to the shrine.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import GROTTO, SiteFloor, chest, cs6, table_lines  # noqa: E402

N = 21
NOTE = ("Concept: the sea caves behind the lagoon's cleft, where the sahagin sleep out of the sun and the swell "
        "booms in the dark.\n"
        "Distinct: tide pools and wet rock, kelp hung in curtains, net racks and shell heaps of a sahagin camp.\n"
        "Topology: B1 the stair foot -> the pool hall -> the long run -> the stair down; B2 the stair foot -> the drip "
        "gallery -> the sunken nave -> the coral stair to the shrine.\n")
W, H = 44, 34


def b1() -> tuple[SiteFloor, dict]:
    f = SiteFloor(N, "wat-lagoon-grotto-b1", "The Lagoon Grotto B1", W, H, script="water/lagoon_grotto.py",
                  place="sea_cave", exit_to=("overworld", "wat_lagoon"))
    g = f.g
    for r in ((4, 4, 13, 12),                                  # the stair foot
              (8, 13, 9, 17), (4, 18, 20, 28),                 # down to the pool hall
              (21, 22, 26, 23), (27, 16, 39, 28),              # east to the net cave
              (32, 8, 33, 15), (28, 3, 39, 7)):                # north to the long run and the stair down
        g.carve(*r, "-")
    g.carve(8, 21, 15, 26, "≈")                                # the pool
    g.carve(30, 19, 33, 22, "≈")
    g.faces(2)
    f.stairs_up(6, 2, "wat-lagoon", "from_grotto")
    f.deco(cs6("kelp_curtain", 1, 2), 9, 14)
    f.deco(cs6("rock_pool"), 18, 19)
    f.deco(cs6("net_rack", 2, 2), 36, 17)
    f.deco(cs6("shell_heap"), 28, 27)
    f.deco(cs6("kelp_rocks"), 12, 6)
    f.look(16, 27, "The swell booms somewhere below. Water runs over your feet and back.",
           "Wet tracks lead east, webbed and broad.")
    f.stairs_down(36, 4, "wat-lagoon-grotto-b2", "arrival")
    f.npcs += [chest(N, "pool_hall", 19, 27), chest(N, "net_cave", 38, 27)]
    return f, {"arrival": [6, 4], "from_b2": [36, 6]}


def b2() -> tuple[SiteFloor, dict]:
    f = SiteFloor(N, "wat-lagoon-grotto-b2", "The Lagoon Grotto B2", W, H, script="water/lagoon_grotto.py",
                  place="sea_cave", exit_to=("overworld", "wat_lagoon"))
    g = f.g
    for r in ((30, 4, 39, 10),                                 # the stair foot
              (34, 11, 35, 15), (18, 16, 39, 21),              # the drip gallery
              (18, 22, 19, 24), (4, 25, 26, 30),               # down into the sunken nave
              (4, 8, 5, 24), (4, 3, 14, 7)):                   # the west run up to the coral stair
        g.carve(*r, "-")
    g.carve(10, 26, 20, 29, "≈")
    g.faces(2)
    f.stairs_up(32, 2, "wat-lagoon-grotto-b1", "from_b2")
    for (x, y) in ((22, 17), (28, 17), (36, 20)):
        f.deco(cs6("coral_growth"), x, y)
    f.deco(cs6("coral_pillar", 1, 2), 24, 25)
    f.deco(cs6("kelp_curtain", 1, 2), 4, 9)
    f.deco(cs6("shell_heap"), 13, 4)
    f.look(22, 28, "The nave's floor dips under black water. Pale shapes drift in it, too slow for fish.",
           "Coral climbs the walls toward a stair in the west.")
    f.stairs_down(8, 4, "wat-lagoon-shrine", "arrival")
    f.npcs += [chest(N, "drip_gallery", 18, 16), chest(N, "nave", 25, 30)]
    return f, {"arrival": [32, 4], "from_shrine": [8, 6]}


def main() -> None:
    for build, head in ((b1, "The Lagoon Grotto B1: the pool hall, the net cave and the long run.\n"),
                        (b2, "The Lagoon Grotto B2: the drip gallery and the sunken nave.\n")):
        f, ents = build()
        print(table_lines([n for n in f.npcs if "chestFlag" in n]))
        print(f.write_floor(head + NOTE, ents, table=GROTTO, backdrop="shoreline"))


if __name__ == "__main__":
    main()
