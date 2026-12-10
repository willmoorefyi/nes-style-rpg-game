"""The Windworks, floors 1 and 2 (docs/CLASSIC_SITES_PLAN.md 7.1 site 23, cs23; band B7) ->
assets-src/maps/wnd-windworks-1.yaml, wnd-windworks-2.yaml.

  python3 -I assets-src/tools/layouts/wind/windworks_lower.py && python3 -I assets-src/tools/build_map.py wnd-windworks-1

Design sheet ~/temp/ff-game/cs7/design/site_23.md 4. Floor 1, the landing deck: the gangway from the airship's
landing -> the main deck over the sky (turbine one; the rigger's table) -> still, the west bridge spans to the cargo
landing (a chest); turning, the north bridge to the lift landing (a chest, the stair up); the east gantry's landing
(a chest) is fixed. Floor 2, the gear hall: the lift landing -> the hall of gear walls and golem cradles (two chests;
the aeronaut's floor) -> the boiler room (a chest) -> the stair up.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import WORKS, chest, cs7, extra, floor, rect, table_lines  # noqa: E402
from windworks_common import EXIT, N, NOTE, turbine  # noqa: E402

SCRIPT = "wind/windworks_lower.py"
T1 = "CS23_TURBINE_1"
W, H = 52, 40


def f1():
    f = floor(N, "wnd-windworks-1", "The Windworks, the landing deck", W, H, SCRIPT, "windworks", EXIT)
    g = f.g
    g.carve(4, 4, 47, 21, "≈")                                 # the open sky under the gantries
    g.carve(12, 22, 13, 31, "≈")
    for r, ch in (((14, 22, 37, 31), "_"),                     # the main deck
                  ((4, 14, 11, 25), "_"),                      # the cargo landing (west)
                  ((20, 4, 31, 9), "_"),                       # the lift landing (north)
                  ((40, 14, 47, 25), "_"),                     # the east landing
                  ((38, 24, 39, 25), "-"),                     # the fixed east gantry
                  ((25, 32, 26, H - 1), "-")):                 # the gangway from the landing
        g.carve(*r, ch)
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": EXIT[0], "targetEntrance": EXIT[1]} for x in (25, 26)]
    f.look(24, 36, "The gangway runs back down to the meadow where the airship waits.")
    turbine(f, T1, (31, 23), (33, 22), rect(12, 24, 13, 25), rect(25, 10, 26, 21), "west", "north", (21, 23))
    f.stairs_up(24, 2, "wnd-windworks-2", "arrival")
    for x, y in ((15, 30), (36, 30), (5, 15), (46, 15)):
        f.deco(cs7("cargo_crates"), x, y)
    f.deco(cs7("mooring_winch", 1, 2), 16, 22, behind_rows=0)   # on the deck edge: both cells block
    f.deco(cs7("wind_sock", 1, 2), 35, 26)
    f.deco(cs7("signal_lamp", 1, 2), 28, 4)
    f.deco(cs7("rope_coil"), 7, 22)
    f.look(27, 28, "A deck of planks hung off the peak on iron chains. Below the rail there is nothing but sky.",
           "Bridges hang folded at the deck's edges, their chains running to a turbine.")
    chests = [chest(N, "cargo", 4, 24), chest(N, "lift", 31, 8), chest(N, "east_landing", 47, 25)]
    return f, {"arrival": [25, 33], "from_2": [24, 5]}, chests


def f2():
    f = floor(N, "wnd-windworks-2", "The Windworks, the gear hall", W, H, SCRIPT, "windworks", EXIT)
    g = f.g
    for r in ((20, 28, 31, 35),                                # the lift landing
              (25, 22, 26, 27), (6, 8, 45, 21),                # the gear hall
              (6, 22, 7, 25), (4, 26, 15, 34)):                # the boiler room
        g.carve(*r, "-")
    g.carve(10, 11, 41, 18, "_")
    g.faces(2)
    f.stairs_down(22, 33, "wnd-windworks-1", "from_2")
    for x in (10, 20, 30, 38):
        f.deco(cs7("gear_wall", 2, 2), x, 6, on_wall=True)
    for x, y in ((9, 12), (17, 12), (33, 12), (41, 12)):
        f.deco(cs7("golem_cradle", 2, 2), x, y)
    f.look(17, 14, "A golem cradle, its straps cut. Its golem is gone; heavy footprints lead up the stair.",
           "A plate on it: \"COLOSSUS FRAME, MARK IV. DO NOT WAKE WITHOUT A RIGGER PRESENT.\"")
    for x, y in ((5, 27), (14, 27)):
        f.deco(cs7("steam_pipe", 1, 2), x, y)
    f.deco(cs7("tool_rack", 1, 2), 10, 24, on_wall=True)
    f.deco(cs7("blueprint_table", 2, 1), 24, 18)
    f.look(24, 18, "Plans of a giant of iron and gears, its joints numbered.",
           "Across them, in red: \"IT WALKS THE FLIGHT DECK STILL. LEAVE IT BE.\"")
    for x, y in ((21, 29), (30, 34)):
        f.deco(cs7("cargo_crates"), x, y)
    f.stairs_up(42, 6, "wnd-windworks-3", "arrival")
    chests = [chest(N, "hall_west", 6, 20), chest(N, "hall_east", 45, 20), chest(N, "boiler", 4, 33)]
    return f, {"arrival": [24, 30], "from_3": [42, 8], "cs23_anchor_aeronaut": [28, 15]}, chests


ROOTED = f1   # its stair up is behind the turbine (turning): a reach root


def main() -> None:
    for build, head in ((f1, "The Windworks 1: the landing deck.\n"), (f2, "The Windworks 2: the gear hall.\n")):
        f, ents, chests = build()
        f.npcs += chests
        print(table_lines(chests))
        roots = [e for e in ents if e.startswith("from_")] if build is ROOTED else None
        print(f.write_floor(head + NOTE, ents, table=WORKS, roots=roots, backdrop="sky_palace", extra=extra(f)))


if __name__ == "__main__":
    main()
