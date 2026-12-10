"""The Hidden Lagoon (docs/CLASSIC_SITES_PLAN.md 7.1 site 21, cs21; band B6) -> assets-src/maps/wat-lagoon.yaml.

  python3 -I assets-src/tools/layouts/water/lagoon.py && python3 -I assets-src/tools/build_map.py wat-lagoon

The step-count tide (M11, design sheet ~/temp/ff-game/cs6/design/site_21.md 3): the lagoon breathes with the sea,
low for 12 steps, high for 12 (`tide: {period: 12, highFlag: CS21_HIGH}`; the counter starts low on every arrival).
At low tide the reef fords show and can be walked; at high tide they are under water (`CS21_HIGH`'s patch). Every ford
is two cells long and has land at both ends, and every islet is at least two cells, so a party caught by the tide
stands on the rocks and paces until the reef shows again (S2 in both tide states). The beach -> ford A -> the outer
islet -> ford B -> the idol rock; from it ford C east to the grotto shore (the stair down), ford D west to the wreck
shelf, ford E north to the shell beach.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import LAGOON, OUT, SiteFloor, chest, cs6, rect, table_lines  # noqa: E402

N = 21
HIGH = "CS21_HIGH"
NOTE = ("Concept: a lagoon hidden in a cleft of the sea cliff east of Onrac, its reef drowned and bared by a tide "
        "that comes and goes as fast as breathing; the sahagin keep an idol on its middle rock.\n"
        "Distinct: open water under the cliff, reef fords that show and drown every twelve steps, a striped tide post "
        "on the beach, a wrecked skiff, net racks and shell heaps, the sahagin idol.\n"
        "Topology: the door -> the beach -> ford A -> the outer islet -> ford B -> the idol rock; ford C -> the "
        "grotto shore (the stair down); ford D -> the wreck shelf; ford E -> the shell beach. Low tide: the fords; "
        "high tide: only the rocks.")
W, H = 52, 40
FORDS = rect(25, 28, 26, 29) + rect(25, 22, 26, 23) + rect(31, 17, 32, 18) + rect(19, 17, 20, 18) + rect(25, 12, 26, 13)


def build() -> SiteFloor:
    f = SiteFloor(N, "wat-lagoon", "The Hidden Lagoon", W, H, script="water/lagoon.py", place="lagoon",
                  exit_to=(OUT, "wat_lagoon"))
    g = f.g
    g.carve(3, 3, 48, 29, "≈")                                 # the lagoon
    for r in ((19, 30, 32, 34), (25, 35, 26, H - 1),           # the beach and the way in
              (23, 24, 28, 27),                                # the outer islet
              (21, 14, 30, 21),                                # the idol rock
              (33, 8, 47, 22),                                 # the grotto shore
              (4, 12, 18, 22),                                 # the wreck shelf
              (17, 4, 34, 11)):                                # the shell beach
        g.carve(*r, "-")
    for r in ((20, 31, 31, 33), (34, 9, 46, 21), (5, 13, 17, 21), (18, 5, 33, 10)):
        g.carve(*r, "_")                                       # wet sand inside the shores
    for c in FORDS:
        g.set(*c, "_")                                         # the reef, bared at low tide
    g.faces(2)
    f.patch("tide", HIGH, FORDS, ground="≈")
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "wat_lagoon"} for x in (25, 26)]
    # the hint (L5): the striped tide post on the beach, by ford A
    f.deco(cs6("tide_post", 1, 2), 27, 30)
    f.look(27, 31, "A tide post, striped white and red. The sea climbs it and falls back while you watch.",
           "Cut in it: \"TWELVE STEPS LOW, TWELVE STEPS HIGH. IF THE REEF DROWNS, STAND ON THE ROCK AND COUNT.\"")
    f.deco(cs6("rock_pool"), 21, 33)
    f.deco(cs6("shell_heap"), 31, 30)
    # the idol rock
    f.deco(cs6("sahagin_idol", 1, 2), 25, 14)
    f.look(25, 15, "A squat idol of green stone with a fish's wide mouth. Fresh fish lie at its feet.",
           "Something keeps it fed.")
    for (x, y) in ((22, 20), (29, 15)):
        f.deco(cs6("kelp_rocks"), x, y)
    # the wreck shelf: the skiff, the nets
    f.deco(cs6("beached_skiff", 2, 1), 6, 20)
    f.deco(cs6("net_rack", 2, 2), 10, 13)
    f.deco(cs6("drowned_sailor", 2, 1), 14, 20)
    # the shell beach
    f.deco(cs6("shell_heap"), 20, 6)
    f.deco(cs6("giant_clam"), 32, 5)
    f.deco(cs6("coral_growth"), 18, 9)
    # the grotto shore: the cleft into the cliff, the stair down
    f.deco(cs6("kelp_curtain", 1, 2), 40, 8)
    f.deco(cs6("coral_pillar", 1, 2), 46, 16)
    f.stairs_down(43, 10, "wat-lagoon-grotto-b1", "arrival")
    f.npcs += [chest(N, "wreck", 5, 14), chest(N, "shells", 33, 9), chest(N, "shore", 46, 21)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [25, 37], "from_grotto": [43, 12], "cs21_anchor_bard": [8, 17]}
    print(f.write_floor("The Hidden Lagoon: the tide's reef, its rocks and shores.\n" + NOTE, ents, table=LAGOON,
                        roots=["from_grotto", "cs21_anchor_bard", [25, 5]], backdrop="shoreline",
                        extra={"tide": {"period": 12, "highFlag": HIGH}}))


if __name__ == "__main__":
    main()
