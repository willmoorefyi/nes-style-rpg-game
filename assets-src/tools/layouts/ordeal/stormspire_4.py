"""The Stormspire 4F, the Storm Crown (docs/CLASSIC_SITES_PLAN.md 7.1 site 16, cs16; band B5) ->
assets-src/maps/ord-stormspire-4.yaml.

  python3 -I assets-src/tools/layouts/ordeal/stormspire_4.py && python3 -I assets-src/tools/build_map.py ord-stormspire-4

The crown (design sheet ~/temp/ff-game/cs5/design/site_16.md 3, 4): the summoners' circle and the storm altar stand in
the north hall, reached from the south hall by one narrow lane; the storm blows down it (no way up) while the crown's
great louvre stands open. Wheel D, in the south hall, trades the lane's gust for the west niche's: unset the niche (the
last storm-caller and his chest) is open, set the lane is still and the niche blows. The Tempest waits at the lane's
head, risen from the circle.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import OUT, STORM_2, chest, cs5, extra, floor, gust, table_lines, wheel  # noqa: E402

N = 16
D = "CS16_LOUVRE_D"
BOSS = (17, 12)
NOTE = ("Concept: the spire's crown, where the storm-callers summoned the storm itself into a circle of bronze; it "
        "came, and stayed.\n"
        "Distinct: the summoners' circle glowing in the floor; the storm altar's caged lightning; lightning rods and "
        "torn banners; the crown's great louvre over the lane.\n"
        "Topology: the stair foot -> the south hall (wheel D, the tablet); D unset: the west niche (the last caller, a "
        "chest); D set: the lane -> its head (the Tempest) -> the north hall (the circle, the altar, the boss chest).")
W, H = 36, 30


def build():
    f = floor(N, "ord-stormspire-4", "The Stormspire 4F", W, H, "ordeal/stormspire_4.py", "storm", (OUT, "ord_stormspire"))
    g = f.g
    for r in ((6, 3, 29, 11),                                  # the north hall
              (17, 12, 17, 16),                                # the lane
              (6, 17, 29, 24),                                 # the south hall
              (4, 20, 5, 21),                                  # the passage to the west niche
              (1, 17, 3, 24)):                                 # the west niche
        g.carve(*r, "-")
    g.faces(2)
    f.stairs_down(17, 23, "ord-stormspire-3", "from_4")
    gust(f, "cs16_lane", (17, 13, 17, 16), "down", 6, calm=D)      # down the lane, unset
    gust(f, "cs16_niche", (4, 20, 5, 21), "right", 6, required=D)  # out of the west niche, set
    wheel(f, D, 10, 17, [(14, 15), (-4, 18)],
          off_says="The wheel grinds round. The crown's louvre swings open and the gale roars down the lane.",
          on_says="The wheel grinds round. The crown's louvre shuts; the lane falls still, and the niche begins to howl.")
    f.deco(cs5("callers_tablet", 1, 2), 24, 17)
    f.look(24, 18, "The callers' last tablet: a circle, a figure in its middle, the wind all round it.",
           "Under it: \"WHAT WE CALLED, WE COULD NOT SEND AWAY. SHUT THE CROWN AND FACE IT.\"")
    # the north hall: the altar, the circle, the rods
    f.deco(cs5("storm_altar", 3, 2), 16, 3)
    f.deco(cs5("summoning_circle", 3, 3), 16, 7, block=False)
    for x in (8, 27):
        f.deco(cs5("lightning_rod", 1, 2), x, 3)
    f.deco(cs5("storm_banner", 1, 2), 12, 3)
    f.deco(cs5("storm_banner", 1, 2), 22, 3)
    f.deco(cs5("cracked_column", 1, 2), 6, 9)
    f.deco(cs5("cracked_column", 1, 2), 29, 9)
    # the south hall and the niche
    f.deco(cs5("wind_harp", 1, 2), 6, 17)
    f.deco(cs5("weathervane", 1, 2), 29, 17)
    f.deco(cs5("wind_bells", 1, 2), 29, 23)
    f.deco(cs5("summoner_remains", 2, 1), 1, 23)
    f.boss(*BOSS, ["tempest", "gargoyle", "gargoyle"],
           "The circle flares. The storm the callers summoned rises out of it, howling: the Tempest!")
    f.npcs += [chest(N, "niche", 3, 18, last=True), chest(N, "crown", 28, 5, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [15, 23], "cs16_anchor_summoner": [2, 22], "r_crown": [20, 9]}
    print(f.write_floor("The Stormspire 4F: the storm crown, its lane and the summoners' circle.\n" + NOTE, ents,
                        table=STORM_2, roots=["r_crown"], backdrop="tower_of_babel", extra=extra(f)))


if __name__ == "__main__":
    main()
