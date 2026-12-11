"""The Hidden Lagoon's pearl shrine (docs/CLASSIC_SITES_PLAN.md 7.1 site 21, cs21; band B6) ->
assets-src/maps/wat-lagoon-shrine.yaml.

  python3 -I assets-src/tools/layouts/water/lagoon_shrine.py && python3 -I assets-src/tools/build_map.py wat-lagoon-shrine

The sahagin's shrine under the lagoon (design sheet ~/temp/ff-game/cs6/design/site_21.md 5): the stair foot -> the
coral court (a chest, the dancer's floor) -> the rope bridge over the shrine pool, where the Tide King and his two
chiefs rise to meet the party (playtest fix 4, CS-L161: the old causeway, four cells wide, let a party walk round the
boss) -> the pearl altar (the boss chest, the giant clam).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import GROTTO, SiteFloor, chest, cs6, table_lines  # noqa: E402
from sites.site_span import pit, span  # noqa: E402

N = 21
NOTE = ("Concept: the sahagin's pearl shrine, a coral hall drowned to the knee, where their prince calls himself the "
        "Tide King.\n"
        "Distinct: coral pillars and growths, a shrine pool crossed by one rope bridge, the pearl altar and its giant clam.\n"
        "Topology: the stair foot -> the coral court -> the rope bridge (the Tide King) -> the altar.")
W, H = 40, 32
BRIDGE_X = 19                                                 # the rope bridge, (19, 10) .. (19, 17)


def build() -> SiteFloor:
    f = SiteFloor(N, "wat-lagoon-shrine", "The Pearl Shrine", W, H, script="water/lagoon_shrine.py", place="coral",
                  exit_to=("overworld", "wat_lagoon"))
    g = f.g
    for r in ((15, 23, 24, 28),                               # the stair foot
              (6, 17, 33, 22),                                # the coral court
              (10, 4, 29, 10)):                               # the altar hall
        g.carve(*r, "-")
    pit(f, BRIDGE_X, 11, 16, 9, 9, seed=2101)                 # the shrine pool, a ragged hollow (CS-L163)
    g.faces(2)
    boss = span(f, "hanging_bridge", BRIDGE_X, 11, 16, "south")
    f.stairs_up(18, 21, "wat-lagoon-grotto-b2", "from_shrine")
    for x in (8, 14, 25, 31):
        f.deco(cs6("coral_pillar", 1, 2), x, 18)
    f.deco(cs6("coral_growth"), 7, 21)
    f.deco(cs6("coral_growth"), 32, 21)
    f.deco(cs6("pearl_altar", 3, 2), 18, 4)
    f.look(19, 5, "The pearl altar. A pearl the size of a fist glows on it, cold as the moon.",
           "Every pearl the sahagin take from the sea ends here.")
    f.deco(cs6("giant_clam"), 12, 5)
    f.deco(cs6("sahagin_idol", 1, 2), 27, 4)
    f.look(BRIDGE_X - 1, 16, "A rope bridge of kelp-cord and driftwood planks sways over the shrine pool.",
           "Something large moves under it, keeping pace with your shadow.")
    f.boss(*boss, ["tide_king", "sahagin_chief", "sahagin_chief"],
           "Halfway over, the bridge lurches. A crowned sahagin heaves up onto the planks with two chiefs at its side: "
           "the Tide King!")
    f.npcs += [chest(N, "court", 6, 22, last=True), chest(N, "altar", 22, 6, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [18, 23], "cs21_anchor_dancer": [20, 7]}
    print(f.write_floor("The Pearl Shrine: the coral court, the causeway and the altar.\n" + NOTE, ents, table=GROTTO,
                        roots=["cs21_anchor_dancer"], backdrop="shoreline"))


if __name__ == "__main__":
    main()
