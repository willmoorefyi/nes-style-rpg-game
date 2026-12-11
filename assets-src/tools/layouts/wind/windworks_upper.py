"""The Windworks, floors 3 and 4 (docs/CLASSIC_SITES_PLAN.md 7.1 site 23, cs23; band B7) ->
assets-src/maps/wnd-windworks-3.yaml, wnd-windworks-4.yaml.

  python3 -I assets-src/tools/layouts/wind/windworks_upper.py && python3 -I assets-src/tools/build_map.py wnd-windworks-3

Design sheet ~/temp/ff-game/cs7/design/site_23.md 5. Floor 3, the mooring gantries: the stair foot on the south
gantry (turbine two; the rigger's table) -> still, the east bridge to the winch landing (a chest); turning, the north
bridge to the mooring mast's landing (the stair up). The west gantry (two chests; the aeronaut's deck) is fixed.
Floor 4, the flight deck: the stair head -> the open deck under the wind socks, an airship's wreck on it -> the Gear
Colossus with two guardians (the boss chest).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import WORKS_2, chest, cs7, extra, floor, rect, table_lines  # noqa: E402
from windworks_common import EXIT, N, NOTE, turbine  # noqa: E402
from sites.site_span import depth, pit, span  # noqa: E402

SCRIPT = "wind/windworks_upper.py"
T2 = "CS23_TURBINE_2"
W, H = 52, 40


def f3():
    f = floor(N, "wnd-windworks-3", "The Windworks, the mooring gantries", W, H, SCRIPT, "windworks", EXIT)
    g = f.g
    g.carve(4, 4, 47, 35, "≈")                                 # the open sky
    for r, ch in (((8, 26, 35, 35), "_"),                      # the south gantry
                  ((4, 12, 13, 21), "_"), ((8, 22, 9, 25), "-"),   # the west gantry and its catwalk
                  ((40, 26, 47, 33), "_"),                     # the winch landing (east)
                  ((16, 4, 27, 11), "_")):                     # the mast landing (north)
        g.carve(*r, ch)
    g.faces(2)
    f.stairs_down(30, 32, "wnd-windworks-2", "from_3")
    turbine(f, T2, (34, 26), (32, 26), rect(36, 28, 39, 29), rect(21, 12, 22, 25), "east", "north", (28, 27))
    f.deco(cs7("mooring_winch", 1, 2), 44, 27, behind_rows=0)
    f.look(44, 28, "A mooring winch, its cable run out into the sky. Whatever was moored here broke free.",
           "From the north landing the mast climbs to the flight deck.")
    for x, y in ((9, 34), (5, 13), (12, 20), (46, 32)):
        f.deco(cs7("cargo_crates"), x, y)
    f.deco(cs7("wind_sock", 1, 2), 10, 26)
    f.deco(cs7("signal_lamp", 1, 2), 26, 4)
    f.stairs_up(18, 2, "wnd-windworks-4", "arrival")
    chests = [chest(N, "west_gantry", 4, 21), chest(N, "west_crates", 13, 12), chest(N, "winch", 47, 26)]
    return f, {"arrival": [29, 31], "from_4": [18, 5], "cs23_anchor_aeronaut_deck": [8, 16]}, chests


def f4():
    f = floor(N, "wnd-windworks-4", "The Windworks, the flight deck", W, H, SCRIPT, "windworks", EXIT)
    g = f.g
    for r, ch in (((20, 30, 31, 35), "-"),                     # the stair head
                  ((8, 6, 43, 23), "_")):                      # the flight deck
        g.carve(*r, ch)
    g.carve(4, 6, 7, 23, "≈")                                  # the sky off the deck's edges
    g.carve(44, 6, 47, 23, "≈")
    pit(f, 25, 24, 29, 7, 7, kind="void", seed=2304)          # the open sky under the deck's tail (CS-L163)
    g.faces(2)
    boss = span(f, "catwalk", 25, 24, 29, "south")
    f.stairs_down(22, 33, "wnd-windworks-3", "from_4")
    f.deco(cs7("airship_wreck", 3, 2), 12, 9)
    f.look(13, 10, "The wreck of a small airship, its envelope torn to ribbons on the gantry.",
           "Its hull is crushed flat, as if something very heavy stood on it.")
    for x, y in ((9, 7), (42, 7), (9, 21), (42, 21)):
        f.deco(cs7("wind_sock", 1, 2), x, y)
    for x, y in ((20, 7), (31, 7)):
        f.deco(cs7("signal_lamp", 1, 2), x, y)
    f.deco(cs7("gear_wall", 2, 2), 34, 4, on_wall=True)
    f.deco(cs7("golem_cradle", 2, 2), 25, 7)
    f.look(25, 8, "The great cradle of the flight deck, empty, its chains snapped.")
    f.look(24, 29, "An iron catwalk, one grating wide, runs up over the open sky to the flight deck.",
           "Its rivets are sheared on one side, as if something very heavy came down it.")
    f.boss(*boss, ["gear_colossus", "guardian", "guardian"],
           "Gears grind and the catwalk sways. A giant of iron drops onto it out of the wind: the Gear Colossus!")
    chests = [chest(N, "stair_head", 31, 34), chest(N, "deck_west", 8, 15, last=True),
              chest(N, "cradle", 28, 8, boss=True)]
    return f, {"arrival": [24, 31]}, chests


ROOTED = f3   # its stair up is behind the turbine (turning): a reach root


def main() -> None:
    for build, head in ((f3, "The Windworks 3: the mooring gantries.\n"), (f4, "The Windworks 4: the flight deck.\n")):
        f, ents, chests = build()
        f.npcs += chests
        print(table_lines(chests))
        roots = [e for e in ents if e.startswith("from_")] if build is ROOTED else None
        print(f.write_floor(head + NOTE, ents, table=WORKS_2, roots=roots, backdrop="sky_palace",
                           extra=extra(f, {"depth": depth(f, "windworks_far", "windworks_mid")} if build is f4 else None)))


if __name__ == "__main__":
    main()
