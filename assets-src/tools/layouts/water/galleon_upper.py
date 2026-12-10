"""The Drowned Galleon's top deck and gun deck (docs/CLASSIC_SITES_PLAN.md 7.1 site 19, cs19; band B6) ->
assets-src/maps/wat-galleon-1.yaml, wat-galleon-2.yaml.

  python3 -I assets-src/tools/layouts/water/galleon_upper.py && python3 -I assets-src/tools/build_map.py wat-galleon-1

Deck 1, the top deck: the bell's ladder up to Onrac -> the forecastle -> the main deck round the masts' stumps (two
chests, the captain's cabin aft with the third) -> the main hatch down. Deck 2, the gun deck: the ladder foot -> the
gun hall and pump A; A unset the starboard cabin is drained (two chests) and the port passage flooded; A set, the port
passage drains to the fore ladder down and the starboard cabin floods (`galleon_common.pump`).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import GALLEON_1, SiteFloor, chest, cs6, rect, table_lines  # noqa: E402
from galleon_common import N, NOTE, plate, pump  # noqa: E402

A = "CS19_PUMP_A"
W, H = 52, 38
EXIT = ("onrac", "galleon")


def deck1() -> tuple[SiteFloor, dict, list]:
    f = SiteFloor(N, "wat-galleon-1", "The Drowned Galleon", W, H, script="water/galleon_upper.py", place="galleon",
                  exit_to=EXIT)
    g = f.g
    for r in ((16, 4, 35, 9),                                  # the forecastle
              (24, 10, 27, 11), (8, 12, 43, 29),               # the main deck
              (24, 30, 27, 31), (14, 32, 37, 35)):             # the captain's cabin
        g.carve(*r, "-")
    g.carve(10, 14, 41, 27, "_")
    g.faces(2)
    f.stairs_up(25, 2, *EXIT)                                  # the door: the bell's ladder up to Onrac
    f.look(24, 4, "The diving bell's ladder runs up through the sea to the bell, and Onrac above.",
           "Below, the galleon's decks are dark and full of the sea's noise.")
    f.deco(cs6("ship_wheel", 1, 2), 33, 4)
    f.deco(cs6("figurehead", 2, 2), 17, 4)
    f.deco(cs6("ship_lantern", 1, 2), 20, 2, on_wall=True)
    f.deco(cs6("ship_lantern", 1, 2), 31, 2, on_wall=True)
    for (x, y) in ((14, 16), (37, 16), (14, 24), (37, 24)):
        f.deco(cs6("gun_carriage", 2, 1), x, y)
    f.deco(cs6("hull_breach", 2, 2), 9, 10, on_wall=True)
    f.deco(cs6("hull_breach", 2, 2), 40, 10, on_wall=True)
    f.deco(cs6("ship_anchor", 1, 2), 42, 26)
    f.deco(cs6("cargo_barrels"), 9, 28)
    f.deco(cs6("cargo_barrels"), 10, 28)
    f.deco(cs6("drowned_sailor", 2, 1), 30, 20)
    f.deco(cs6("captains_desk", 2, 1), 24, 32)
    f.look(25, 33, "The captain's desk. The log lies open on it, its last page legible under the silt:",
           "\"Hold flooding. Bosun says the pumps can only shift her, not empty her. God keep us.\"")
    f.stairs_down(25, 22, "wat-galleon-2", "arrival")
    chests = [chest(N, "bow", 34, 8), chest(N, "main_deck", 9, 13), chest(N, "cabin", 36, 34)]
    return f, {"arrival": [25, 5], "from_d2": [25, 24], "cs19_anchor_beastmaster": [12, 20]}, chests


def deck2() -> tuple[SiteFloor, dict, list]:
    f = SiteFloor(N, "wat-galleon-2", "The Drowned Galleon, gun deck", W, H, script="water/galleon_upper.py",
                  place="galleon", exit_to=EXIT)
    g = f.g
    for r in ((18, 4, 33, 9),                                  # the ladder foot
              (24, 10, 27, 11), (16, 12, 35, 24),              # the gun hall
              (3, 12, 9, 26),                                  # the port room, its ladder down
              (42, 12, 48, 26)):                               # the starboard cabin
        g.carve(*r, "-")
    port, star = rect(10, 17, 15, 18), rect(36, 17, 41, 18)
    g.faces(2)
    f.stairs_up(25, 2, "wat-galleon-1", "from_d2")
    pump(f, A, 22, 12, star, port, "starboard cabin", "port passage", cocks=((34, 10), (17, 10)))
    plate(f, 29, 12, "Scratched under it: \"FORE LADDER BY PORT. STORES BY STARBOARD.\"")
    for (x, y) in ((17, 15), (33, 15), (17, 21), (33, 21)):
        f.deco(cs6("gun_carriage", 2, 1), x, y)
    f.deco(cs6("hammocks_wet", 2, 1), 19, 10, on_wall=True)
    f.deco(cs6("cargo_barrels"), 47, 13)
    f.deco(cs6("cargo_barrels"), 47, 14)
    f.deco(cs6("drowned_sailor", 2, 1), 5, 24)
    f.stairs_down(5, 14, "wat-galleon-3", "arrival")
    chests = [chest(N, "gun_hall", 34, 24), chest(N, "star_a", 43, 25), chest(N, "star_b", 48, 20)]
    return f, {"arrival": [25, 5], "from_d3": [6, 16], "r_port": [8, 20], "r_star": [44, 20]}, chests


def main() -> None:
    for build, head, table, roots in (
            (deck1, "The Drowned Galleon, deck 1: the top deck and the captain's cabin.\n", GALLEON_1, None),
            (deck2, "The Drowned Galleon, deck 2: the gun deck and pump A.\n", GALLEON_1, ["from_d3", "r_port", "r_star"])):
        f, ents, chests = build()
        f.npcs += chests
        print(table_lines(chests))
        print(f.write_floor(head + NOTE, ents, table=table, roots=roots, backdrop="water_temple"))


if __name__ == "__main__":
    main()
