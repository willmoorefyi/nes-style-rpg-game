"""The Stormspire 1F, the Windward Hall (docs/CLASSIC_SITES_PLAN.md 7.1 site 16, cs16; band B5) ->
assets-src/maps/ord-stormspire-1.yaml.

  python3 -I assets-src/tools/layouts/ordeal/stormspire_1.py && python3 -I assets-src/tools/build_map.py ord-stormspire-1

Gusts (M5; design sheet ~/temp/ff-game/cs5/design/site_16.md 3): the storm blows in through the louvres, and every
step inside a gust drifts the party a cell downwind (playtest fix 4, CS-L180: walking against it gets nowhere, the
field draws the wind racing through). The hall's wind wheel A turns two louvres against each other:
unset the west louvre stands open and its gust blows out of the west passage into the hall (no way west), the east
louvre shut; set they trade, and the east passage blows. So the east wing's two chests ask A unset, the west wing's
stair up A set. Leaving a wing is always with the wind. The callers' tablet by the wheel gives the rule.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import OUT, STORM_1, chest, cs5, extra, floor, gust, table_lines, wheel  # noqa: E402

N = 16
A = "CS16_LOUVRE_A"
NOTE = ("Concept: the storm-callers' spire on its sea stack; the callers let the storm in through louvred windows and "
        "walked where they had shut them.\n"
        "Distinct: wet sea-grey halls; tall wooden louvres open on the storm, wind streaks blasting through them; "
        "bronze wind wheels; wind bells and weathervanes.\n"
        "Topology: the door -> the hall (wheel A, the tablet, a chest); A unset: the east passage -> the east wing "
        "(two chests); A set: the west passage -> the west wing and the stair up.")
W, H = 36, 30


def build():
    f = floor(N, "ord-stormspire-1", "The Stormspire 1F", W, H, "ordeal/stormspire_1.py", "storm", (OUT, "ord_stormspire"))
    g = f.g
    for r in ((12, 17, 23, 25),                                # the hall
              (17, 26, 18, H - 1),                             # the way in from the door
              (6, 20, 11, 21), (24, 20, 29, 21),               # the west and east passages
              (1, 5, 5, 24), (30, 5, 34, 24)):                 # the west and east wings
        g.carve(*r, "-")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "ord_stormspire"} for x in (17, 18)]
    gust(f, "cs16_west", (6, 20, 11, 21), "right", 1, calm=A)       # out of the west passage, unset
    gust(f, "cs16_east", (24, 20, 29, 21), "left", 1, required=A)   # out of the east passage, set
    wheel(f, A, 15, 17, [(8, 18), (-26, 18)],
          off_says="The wheel grinds round. The west louvre swings open and the storm howls in; the east one shuts.",
          on_says="The wheel grinds round. The west louvre shuts and the hall goes still; the east one swings open.")
    f.deco(cs5("callers_tablet", 1, 2), 20, 17)
    f.look(20, 18, "A storm-callers' tablet: a window, a wind, a little figure blown along.",
           "Then the window shut, and the figure standing still.")
    f.deco(cs5("wind_bells", 1, 2), 12, 24)
    f.deco(cs5("weathervane", 1, 2), 23, 24)
    f.deco(cs5("storm_banner", 1, 2), 1, 22)
    f.deco(cs5("cracked_column", 1, 2), 34, 5)
    f.deco(cs5("feather_nest"), 30, 5)
    f.deco(cs5("wind_harp", 1, 2), 34, 22)
    f.stairs_up(2, 3, "ord-stormspire-2", "arrival")
    f.npcs += [chest(N, "hall", 22, 19), chest(N, "east_low", 33, 23), chest(N, "east_high", 31, 7)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [17, 26], "from_2": [3, 5]}
    print(f.write_floor("The Stormspire 1F: the windward hall, its two wings and wheel A.\n" + NOTE, ents,
                        table=STORM_1, roots=["from_2"], backdrop="tower_of_babel", extra=extra(f)))


if __name__ == "__main__":
    main()
