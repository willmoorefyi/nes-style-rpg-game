"""The Stormspire 3F, the Storm Ledges (docs/CLASSIC_SITES_PLAN.md 7.1 site 16, cs16; band B5) ->
assets-src/maps/ord-stormspire-3.yaml.

  python3 -I assets-src/tools/layouts/ordeal/stormspire_3.py && python3 -I assets-src/tools/build_map.py ord-stormspire-3

Outside ledges and standing gusts (M5; design sheet ~/temp/ff-game/cs5/design/site_16.md 3): a ledge runs round the
spire's waist over the sea. The storm blows up the east ledge and down the west one, drifting the party a cell with
every step there (CS-L180), so the ring is walked one way only (south, east, north, west): against the wind a step
gets nowhere. The east spur (the aeronaut's wreck and a chest) opens off the east ledge, the west door into the stair
hall off the west one; a step across the wind drifts on the slant, so both are reached on the way round. The
aeronaut's slate and the caller's chalk give the rule.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import OUT, STORM_2, chest, cs5, extra, floor, gust, table_lines  # noqa: E402

N = 16
NOTE = ("Concept: the spire's waist, its walls broken open on the storm; a ledge of the stack's own rock runs round "
        "it over the sea far below.\n"
        "Distinct: open sky and the sea; ledge rock against the spire's dressed stone; wind streaks up the east ledge "
        "and down the west; an aeronaut's glider wrecked on a spur.\n"
        "Topology: the stair niche -> the south ledge -> the east ledge (drifted north; its spur) -> "
        "the north ledge under the spire's upper wall (a corner chest) -> the west ledge (drifted south; the door) -> the stair hall "
        "and the stair up.")
W, H = 36, 30
RING = (4, 4, 31, 25)


def build():
    f = floor(N, "ord-stormspire-3", "The Stormspire 3F", W, H, "ordeal/stormspire_3.py", "storm", (OUT, "ord_stormspire"))
    g = f.g
    g.carve(1, 4, W - 2, H - 2, "≈")                           # the sea far below, east, south and west
    x0, y0, x1, y1 = RING
    g.carve(x0, y0, x1, y1, "_")                               # the ledge ring (its core walled again below)
    g.carve(x0 + 2, y0 + 2, x1 - 2, y1 - 2, "W")
    for r in ((32, 14, 34, 17),                                # the east spur (the wreck)
              (2, 21, 3, 22)):                                 # the west spur
        g.carve(*r, "_")
    for r in ((6, 14, 6, 15),                                  # the west door into the stair hall
              (7, 12, 12, 16),                                 # the stair hall
              (14, 18, 21, 23)):                               # the stair niche (from 2F), open on the south ledge
        g.carve(*r, "-")
    g.faces(2)
    f.stairs_down(17, 19, "ord-stormspire-2", "from_3")
    f.stairs_up(8, 10, "ord-stormspire-4", "arrival")
    gust(f, "cs16_east_ledge", (30, 8, 31, 21), "up", 1)        # up the east ledge
    gust(f, "cs16_west_ledge", (4, 8, 5, 21), "down", 1)        # down the west ledge
    f.deco(cs5("glider_wreck", 2, 2), 33, 16)
    f.look(33, 17, "An aeronaut's glider, wrecked on the spur. Its compass still swings.",
           "A slate is lashed to the frame: \"Tried to walk down the east ledge into the wind. It blew me up it.\"")
    f.deco(cs5("lightning_rod", 1, 2), 14, 18)
    f.deco(cs5("summoner_remains", 2, 1), 19, 23)
    f.look(18, 23, "A storm-caller, fallen at the niche's mouth. Chalked on the stone by his hand:",
           "\"UP THE EAST, DOWN THE WEST. WALK WITH THE WIND; NO ONE WALKS AGAINST IT.\"")
    f.deco(cs5("storm_banner", 1, 2), 12, 12)
    f.deco(cs5("feather_nest"), 2, 22)
    f.deco(cs5("weathervane", 1, 2), 21, 18)
    f.npcs += [chest(N, "wreck", 34, 14), chest(N, "north_corner", 4, 4)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [16, 20], "from_4": [9, 12], "cs16_anchor_aeronaut": [32, 16]}
    print(f.write_floor("The Stormspire 3F: the storm ledges round the spire's waist.\n" + NOTE, ents,
                        table=STORM_2, roots=["from_4"], backdrop="tower_of_babel", extra=extra(f)))


if __name__ == "__main__":
    main()
