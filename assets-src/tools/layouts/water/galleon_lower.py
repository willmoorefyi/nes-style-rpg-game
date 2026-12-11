"""The Drowned Galleon's orlop and hold (docs/CLASSIC_SITES_PLAN.md 7.1 site 19, cs19; band B6) ->
assets-src/maps/wat-galleon-3.yaml, wat-galleon-4.yaml.

  python3 -I assets-src/tools/layouts/water/galleon_lower.py && python3 -I assets-src/tools/build_map.py wat-galleon-3

Deck 3, the orlop: the ladder foot -> the cable tier and pump B; B unset the sail locker is drained (a chest) and the
bilge walk flooded; B set, the bilge walk drains to the hold's hatch and the sail locker floods. Deck 4, the hold:
the hatch foot -> the cargo rows (a chest, the apothecary's corner) -> a plank gangway down over the broken well of
the hold, where the Wreck Naga rises to meet the party (playtest fix 4, CS-L161: the old 2-wide companionway let a
party step round the boss) -> the treasure hold (the boss chest).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import GALLEON_2, SiteFloor, chest, cs6, rect, table_lines  # noqa: E402
from galleon_common import N, NOTE, plate, pump  # noqa: E402
from sites.site_span import depth, pit, span  # noqa: E402

B = "CS19_PUMP_B"
W, H = 48, 36
EXIT = ("onrac", "galleon")


def deck3() -> tuple[SiteFloor, dict, list]:
    f = SiteFloor(N, "wat-galleon-3", "The Drowned Galleon, orlop", W, H, script="water/galleon_lower.py",
                  place="galleon", exit_to=EXIT)
    g = f.g
    for r in ((4, 4, 13, 10),                                  # the ladder foot
              (8, 11, 9, 13), (4, 14, 30, 21),                 # the cable tier
              (17, 28, 30, 32),                                # the sail locker
              (34, 6, 44, 30)):                                # the bilge's end, the hatch down
        g.carve(*r, "-")
    locker, bilge = rect(23, 22, 24, 27), rect(31, 17, 33, 18)
    g.faces(2)
    f.stairs_up(6, 2, "wat-galleon-2", "from_d3")
    pump(f, B, 12, 14, locker, bilge, "sail locker", "bilge walk", cocks=((26, 12), (29, 12)))
    plate(f, 16, 14, "Scratched under it: \"HOLD BY THE BILGE. SAILS BY THE LOCKER.\"")
    f.deco(cs6("hammocks_wet", 2, 1), 18, 12, on_wall=True)
    f.deco(cs6("cargo_barrels"), 5, 20)
    f.deco(cs6("cargo_barrels"), 6, 20)
    f.deco(cs6("ship_anchor", 1, 2), 28, 15)
    f.deco(cs6("bulkhead_jammed", 2, 2), 40, 4, on_wall=True)
    f.look(41, 6, "A bulkhead door, jammed shut by the hull's settling. Something heavy shifts behind it.",
           "The hatch down to the hold stands open beside it.")
    f.stairs_down(36, 7, "wat-galleon-4", "arrival")
    chests = [chest(N, "tier", 4, 15), chest(N, "locker", 29, 31), chest(N, "bilge", 43, 29)]
    return f, {"arrival": [6, 4], "from_d4": [36, 9], "r_locker": [20, 30], "r_bilge": [38, 20]}, chests


def deck4() -> tuple[SiteFloor, dict, list]:
    f = SiteFloor(N, "wat-galleon-4", "The Drowned Galleon, hold", 44, 34, script="water/galleon_lower.py",
                  place="galleon", exit_to=EXIT)
    g = f.g
    for r in ((30, 4, 39, 10),                                 # the hatch foot
              (33, 11, 34, 13), (6, 14, 39, 20),               # the cargo rows
              (10, 27, 30, 32)):                               # the treasure hold
        g.carve(*r, "-")
    g.carve(11, 30, 29, 32, "≈")                               # the sea in the hold's bottom
    g.carve(18, 30, 21, 32, "-")
    pit(f, 19, 21, 26, 7, 7, kind="void", seed=1906,          # the broken well under the companionway (CS-L163)
        keep={(x, y) for x in range(25, 29) for y in range(26, 30)})
    g.faces(2)
    boss = span(f, "gangway", 19, 21, 26, "north")
    f.stairs_up(32, 2, "wat-galleon-3", "from_d4")
    for x in (8, 12, 26, 30):
        f.deco(cs6("cargo_barrels"), x, 15)
        f.deco(cs6("cargo_barrels"), x, 19)
    f.deco(cs6("gun_carriage", 2, 1), 15, 17)
    f.deco(cs6("drowned_sailor", 2, 1), 36, 18)
    f.deco(cs6("ship_lantern", 1, 2), 16, 12, on_wall=True)
    f.deco(cs6("figurehead", 2, 2), 26, 27)
    f.look(27, 29, "The galleon's spare figurehead, a queen of the sea, lies crated on her back among the coin chests.",
           "The gold under her is green with the sea.")
    f.look(18, 21, "A single gangway plank runs down over the broken well into the treasure hold.",
           "Below it the well drops away into the dark of the bilge.")
    f.boss(*boss, ["wreck_naga", "sahagin", "sahagin"],
           "The plank shudders. Something stirs in the dark below and a scaled shape coils up across the gangway: "
           "the Wreck Naga!")
    chests = [chest(N, "coin", 10, 28), chest(N, "cargo", 6, 20, last=True),
              chest(N, "treasure", 19, 32, boss=True)]                     # the boss chest last (site order)
    return f, {"arrival": [32, 4], "cs19_anchor_apothecary": [38, 19]}, chests


def main() -> None:
    for build, head, roots in (
            (deck3, "The Drowned Galleon, deck 3: the orlop and pump B.\n", ["from_d4", "r_locker", "r_bilge"]),
            (deck4, "The Drowned Galleon, deck 4: the hold and its treasure.\n", None)):
        f, ents, chests = build()
        f.npcs += chests
        print(table_lines(chests))
        more = {"depth": depth(f, "galleon_far", "galleon_mid")} if build is deck4 else None
        print(f.write_floor(head + NOTE, ents, table=GALLEON_2, roots=roots, backdrop="water_temple", extra=more))


if __name__ == "__main__":
    main()
