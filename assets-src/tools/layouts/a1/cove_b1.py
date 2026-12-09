"""Smugglers' Cove B1 (docs/CLASSIC_SITES_PLAN.md 7.1 site 3, cs03; band B1) -> assets-src/maps/a1-cove-b1.yaml.

  python3 -I assets-src/tools/layouts/a1/cove_b1.py && python3 -I assets-src/tools/build_map.py a1-cove-b1

The sea cave under the beacon tower. Its first transition is the stair up to the cove islet (the world door
`a1_cove`, reached from outside over the beacon's causeway: `reachNeeds: [CS03_BEACON]`), its only door; a plank
bridge crosses the tidewater to the stair down to B2. The keepers' old stair in the north-west room (beacon-2x3: once
fallen in) climbs to the grotto under the tower and comes out in the islet's cave mouth on the grotto's islet bank
(a same-site transition, M8), across the water from the tower ledge; the keepers' raft there (CS03_RAFT) joins the
two, a shortcut tower <-> cove.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import COVE, OUT, SiteFloor, art, chest, place, table_lines  # noqa: E402

N = 3
NOTE = ("Concept: a sea cave under Pravoka's signal tower, open to the Aldi by a mouth on the islet offshore, its "
        "keepers' stair climbing to the grotto under the tower; Bikke's deserters store their plunder here.\n"
        "Distinct: a long tidewater hall crossed by one plank bridge; a stair up to the islet's cave mouth; rock "
        "ledges above the water where the deserters stack their crates; the keepers' stair up to the grotto.\n"
        "Topology: B1 (the islet stair, its only door) -> the tidewater hall -> the plank bridge -> the stair "
        "down to B2 (the dock, the boss); the north-west room's keepers' stair -> the grotto's islet bank (the "
        "raft there joins it to the tower ledge once wound across).")
W, H = 44, 32


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-cove-b1", "Smugglers' Cove B1", W, H, script="a1/cove_b1.py", place="sea_cave",
                  exit_to=(OUT, "a1_cove"))
    g = f.g
    for r in ((4, 5, 13, 12), (8, 13, 9, 13), (30, 4, 39, 10), (35, 11, 36, 13), (4, 14, 39, 27)):
        g.carve(*r, "-")
    g.rect(4, 18, 39, 22, "≈")               # the tidewater
    g.rect(20, 18, 21, 22, "=")              # the plank bridge
    for x, y in ((6, 15), (12, 26), (27, 16), (38, 25), (31, 9), (5, 11)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(34, 2, OUT, "a1_cove")         # the islet door: the floor's first transition (D-CS12)
    f.stairs_up(8, 3, "a1-lighthouse-grotto", "islet")   # beacon-2x3: the keepers' stair up to the grotto's islet
    f.deco([["stairwell_0_0", "stairwell_0_1"], ["stairwell_1_0", "stairwell_1_1"]], 36, 25, walkable_rows=[0])
    f.transitions += [{"x": x, "y": 25, "targetMap": "a1-cove-b2", "targetEntrance": "arrival"} for x in (36, 37)]
    for (x, y), what in (((10, 6), "smuggler_crates"), ((11, 6), "rum_keg"), ((31, 5), "fishing_net_coil")):
        f.deco(art(what), x, y)                    # CS-1 art: the deserters' stores
    for x in (14, 28):
        place(f, "stalagmite", x, 24)
    place(f, "wall_torch", 32, 2)
    place(f, "cobweb", 5, 3)
    f.look(10, 4, "The keepers' old stair climbs into the rock, cleared of the fall that once choked it.",
           "Sea air comes down it, and the drip of the grotto under the tower.")
    f.look(22, 17, "The plank bridge is new rope and old wood, lashed to iron rings in the rock.",
           "Someone crosses here often, and carries something heavy.")
    f.look(3, 16, "Tidewater laps at the ledge. Weed hangs from the rock above it at the height of a man.",
           "At high tide the cave must fill almost to the roof.")
    f.look(34, 3, "Steps climb to a cave mouth. Daylight and the cries of gulls come down them.",
           "The islet offshore, you guess, below the tower.")
    f.npcs += [chest(N, "ledge", 5, 26), chest(N, "islet_store", 39, 9)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"islet": [34, 4], "grotto_stair": [8, 5], "from_b2": [35, 25]}
    print(f.write_floor("Smugglers' Cove B1: the tidewater hall under the beacon tower.\n" + NOTE, ents, table=COVE,
                        roots=["grotto_stair", "from_b2"], backdrop="shoreline"))


if __name__ == "__main__":
    main()
