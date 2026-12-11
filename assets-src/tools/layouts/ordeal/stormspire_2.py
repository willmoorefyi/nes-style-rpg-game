"""The Stormspire 2F, the Louvre Gallery (docs/CLASSIC_SITES_PLAN.md 7.1 site 16, cs16; band B5) ->
assets-src/maps/ord-stormspire-2.yaml.

  python3 -I assets-src/tools/layouts/ordeal/stormspire_2.py && python3 -I assets-src/tools/build_map.py ord-stormspire-2

Two wheels (M2 toggles over M5 gusts; design sheet ~/temp/ff-game/cs5/design/site_16.md 3): in the gallery wheel B
trades the north stair-well's gust (unset blowing down it) for the east passage's (set blowing out of it); the east
room's chest asks B unset, the north room B set. In the north room wheel C calms the gust in the passage to the
stair alcove (the stair up and a chest). The callers' wind bells by each wheel ring the rule.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import OUT, STORM_1, chest, cs5, extra, floor, gust, table_lines, wheel  # noqa: E402

N = 16
B, C = "CS16_LOUVRE_B", "CS16_LOUVRE_C"
NOTE = ("Concept: the callers' gallery, where the louvres were set against each other so that one wind always blew.\n"
        "Distinct: a long gallery of louvres; the north stair-well's gale; the stair alcove behind a howling passage.\n"
        "Topology: the stair foot -> the gallery (wheel B); B unset: the east passage -> the east room (a chest); B set: "
        "the north well -> the north room (wheel C, a chest); C set: the passage -> the alcove (a chest, the stair up).")
W, H = 36, 30


def build():
    f = floor(N, "ord-stormspire-2", "The Stormspire 2F", W, H, "ordeal/stormspire_2.py", "storm", (OUT, "ord_stormspire"))
    g = f.g
    for r in ((2, 20, 10, 26),                                 # the stair foot
              (11, 22, 12, 23),                                # its door into the gallery
              (13, 17, 22, 27),                                # the gallery
              (17, 10, 18, 16),                                # the north well
              (11, 3, 23, 9),                                  # the north room
              (24, 5, 27, 6),                                  # the passage to the alcove
              (28, 3, 33, 9),                                  # the stair alcove
              (23, 21, 28, 22),                                # the east passage
              (29, 16, 34, 27)):                               # the east room
        g.carve(*r, "-")
    g.faces(2)
    f.stairs_down(4, 21, "ord-stormspire-1", "from_2")
    gust(f, "cs16_well", (17, 10, 18, 16), "down", 1, calm=B)      # down the north well, unset
    gust(f, "cs16_east2", (23, 21, 28, 22), "left", 1, required=B) # out of the east passage, set
    gust(f, "cs16_alcove", (24, 5, 27, 6), "left", 1, calm=C)      # out of the alcove passage, unset
    wheel(f, B, 15, 17, [(-24, 19)],
          off_says="The wheel grinds round. A louvre slams open somewhere above and the well howls; the east goes still.",
          on_says="The wheel grinds round. The well falls quiet; a louvre slams open in the east passage.")
    wheel(f, C, 21, 3, [(24, 3)],
          off_says="The wheel grinds round. The louvre over the passage swings open and the storm pours in.",
          on_says="The wheel grinds round. The louvre over the passage shuts, and the passage is still.")
    f.deco(cs5("wind_bells", 1, 2), 13, 17)
    f.look(13, 18, "Wind bells, ringing. A plate under them reads:",
           "\"ONE WINDOW OPEN, ONE WINDOW SHUT. THE WIND MUST GO SOMEWHERE.\"")
    f.deco(cs5("wind_bells", 1, 2), 23, 3)
    f.look(23, 4, "Wind bells. The plate under these reads:", "\"SHUT THE STORM OUT, AND WALK UP.\"")
    f.deco(cs5("storm_banner", 1, 2), 22, 26)
    f.deco(cs5("cracked_column", 1, 2), 13, 26)
    f.deco(cs5("weathervane", 1, 2), 11, 8)
    f.deco(cs5("wind_harp", 1, 2), 34, 26)
    f.deco(cs5("feather_nest"), 2, 26)
    f.stairs_up(30, 1, "ord-stormspire-3", "arrival")
    f.npcs += [chest(N, "east_room", 33, 17), chest(N, "north_room", 12, 4), chest(N, "alcove", 33, 8)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [4, 20], "from_3": [31, 3]}
    print(f.write_floor("The Stormspire 2F: the louvre gallery, the north room and the stair alcove.\n" + NOTE, ents,
                        table=STORM_1, roots=["from_3"], backdrop="tower_of_babel", extra=extra(f)))


if __name__ == "__main__":
    main()
