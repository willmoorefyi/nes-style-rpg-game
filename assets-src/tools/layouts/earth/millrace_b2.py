"""Nerrick's Millrace B2, the Pump Galleries (docs/CLASSIC_SITES_PLAN.md 7.1 site 28, cs28; band B4) ->
assets-src/maps/ert-millrace-b2.yaml.

  python3 -I assets-src/tools/layouts/earth/millrace_b2.py && python3 -I assets-src/tools/build_map.py ert-millrace-b2

Two chambers, both brimming when you come down the stair, their gates open and pouring (playtest fix 2, the user
2026-12-10: "the B2 water gates open and the water level high for both the first and second pool"; CS-L147). Lock B's
pontoon floats to the wheel loft; drain B (its capstan by the stair) to walk its bed past the sunken barge and through
its culvert east under the gallery to C's ledge, where C's capstan is; drain C and its bed leads to the spillway, a
slick one-way chute down to B3. C full floats its pontoon to the culvert alcove. The hatch from B3 comes up by the
stair (it opens only from below).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import RACE_B2, WALL, SiteFloor, chest, cs3, deco_at, place, table_lines  # noqa: E402
from millrace_common import N, Lock, build_lock, rails  # noqa: E402

NOTE = ("Concept: the pump galleries, where the race drove the great wheel that drained the Deepmine; two locks in "
        "line, the second still full where the blast never reached it.\n"
        "Distinct: the great pump wheel in its loft over Lock B; a dwarf barge sunk in B's bed; Lock C brimming, a chalk "
        "warning by its capstan; the spillway's chevron-cut chute; a trapdoor with no ring on this side.\n"
        "Topology: the stair hall (both locks HIGH) -> B drained -> B's bed -> its culvert -> C's ledge; C drained -> its bed -> the spillway "
        "(one way) -> B3; B HIGH (as found): the pontoon to the wheel loft; C HIGH: the pontoon to the culvert alcove; the hatch "
        "from B3 up into the stair hall (one way).")
W, H = 52, 40
LOCK_B = Lock("B", bed=(14, 4, 21, 9), pontoon=(4, 14, 21), gate=(13, 2), capstan=(8, 4), gauge=(10, 4), base_high=True,
              culverts=[(20, 10), (20, 11), (20, 12), (20, 13)] + [(x, 14) for x in range(20, 31)])
SPILL = (40, 12)                # the drain's hole, a niche cut into C's south wall (playtest fix 2026-12-09, CS-L112)
SPILL_TOP = (40, 11)            # its head, the bed's last row: the water runs south down into the hole
LOCK_C = Lock("C", bed=(36, 4, 43, 11), pontoon=(4, 36, 43), gate=(35, 2), capstan=(31, 11), gauge=(33, 11),
              base_high=True, keep_dry=[SPILL_TOP, SPILL])


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-millrace-b2", "The Millrace B2", W, H, script="earth/millrace_b2.py", place="millrace",
                  exit_to=("overworld", "ert_millrace"))
    g = f.g
    for r in ((4, 4, 22, 12),                                  # the stair hall, Lock B and its rails
              (23, 4, 26, 7),                                  # the wheel loft (over B's pontoon, east)
              (31, 4, 34, 14), (35, 4, 44, 11),                # C's ledge, Lock C and its rails
              (45, 4, 48, 8),                                  # the culvert alcove (C's pontoon, east)
              (6, 13, 12, 20), (7, 21, 9, 26), (5, 27, 14, 30)):   # the stair hall's south end, the old pump-men's mess
        g.carve(*r, "-")
    for x in range(13, 23):                                    # B's bed and C's ledge are rails' rooms; walls round them
        for y in (11, 12, 13):
            g.set(x, y, "W")
    g.rect(44, 9, 44, 11, "W")                                 # C's east wall below the alcove
    g.set(*SPILL, "-")                                         # the spillway's niche in C's south wall
    g.faces(2)
    f.stairs_up(5, 2, "ert-millrace-b1", "from_b2")
    build_lock(f, LOCK_B)
    build_lock(f, LOCK_C)
    rails(f, [(13, y) for y in range(4, 10) if y not in (4, 8)] + [(22, y) for y in range(4, 10) if y != 4]
          + [(x, 10) for x in range(13, 23) if x != 20])
    rails(f, [(35, y) for y in range(4, 12) if y not in (4, 9)] + [(44, y) for y in range(4, 9) if y != 4])
    f.deco(cs3("slipway_steps_e"), 13, 8, block=False)
    f.deco(cs3("slipway_steps_e"), 13, 4, block=False)
    f.deco(cs3("slipway_steps_e"), 35, 4, block=False)
    f.deco(cs3("slipway_steps_e"), 35, 9, block=False)
    # the sunken barge lies on B's bed: under the water as found, bared (and solid) once B is drained (CS-L147)
    hull = [(16 + i, 6 + j) for j in (0, 1) for i in (0, 1)]
    b_water = next(p for p in f.patches if p["id"] == "cs28_b_water")
    b_water["cells"] = [c for c in b_water["cells"] if tuple(c) not in hull]
    f.patch("cs28_b_barge", LOCK_B.flag, hull, ground="_", terrain=WALL,
            objects=[deco_at("sunken_barge", 16, 6, 2, 2, behind_rows=0)])
    f.patches[-1]["bake_with"], b_water["bake_with"] = ["cs28_b_water"], ["cs28_b_barge"]   # one bed, no seam
    f.deco(cs3("pump_wheel", 2, 2), 24, 4, behind_rows=0)
    f.look(23, 7, "The great pump wheel, its paddles green with weed.", "It turned the pumps that kept the Deepmine dry.")
    f.deco(cs3("rail_signboard", 1, 2), 33, 6, behind_rows=0)
    f.look(33, 7, "Chalked on a board by the capstan: \"C: keep it HIGH or the spill runs dry. - N.\"",
           "The same hand has drawn a chute, and an arrow pointing down.")
    # the spillway: its head in C's bed, a floor cell kept out of C's water, gated and leading down only with C drained
    f.deco(cs3("spillway_drain", 1, 2), *SPILL_TOP, walkable_rows=[0, 1])   # the water runs down into the hole
    f.gates += [{"x": x, "y": y, "requiredFlag": LOCK_C.flag, "permanent": False,
                 "message": "The spillway is under the water. Drain the chamber first."} for x, y in (SPILL_TOP, SPILL)]
    f.transitions.append({"x": SPILL[0], "y": SPILL[1], "targetMap": "ert-millrace-b3", "targetEntrance": "chute_foot",
                          "requiredFlag": LOCK_C.flag})
    f.look(41, 11, {"condition": LOCK_C.flag, "text": [
        "The spillway: slick stone cut with chevrons, running down into a hole in the wall's foot.",
        "Water still trickles down it into the dark. There is no climbing back up it."]},
        {"text": ["Under the water a chute runs down through the floor of the lock.", "Only a drained lock would show its head."]})
    # the hatch from B3: a trapdoor in the floor with no ring on this side (its transition is B3's only)
    f.deco(cs3("trapdoor_shut"), 10, 18)
    f.look(10, 18, "A trapdoor with no ring on this side. It opens from below.")
    place(f, "barrel_tipped", 46, 7)
    f.look(11, 28, "The pump-men's mess: a long table, benches, a cold hearth.",
           "Forty years of dust on the plates.")
    place(f, "barrels", 13, 29)
    f.npcs += [chest(N, "wheel_loft", 26, 7), chest(N, "barge", 19, 7), chest(N, "alcove", 47, 5)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [6, 4], "hatch": [10, 19], "r_loft": [23, 6], "r_spill": [40, 11], "r_cledge": [32, 12]}
    print(f.write_floor("The Millrace B2: the pump galleries, Locks B and C and the spillway.\n" + NOTE, ents,
                        table=RACE_B2, roots=["hatch", "r_loft", "r_spill", "r_cledge"], backdrop="cave"))


if __name__ == "__main__":
    main()
