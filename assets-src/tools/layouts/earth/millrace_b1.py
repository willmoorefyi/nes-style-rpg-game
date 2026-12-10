"""Nerrick's Millrace B1, the Culvert and the Upper Lock (docs/CLASSIC_SITES_PLAN.md 7.1 site 28, cs28; band B4) ->
assets-src/maps/ert-millrace-b1.yaml.

  python3 -I assets-src/tools/layouts/earth/millrace_b1.py && python3 -I assets-src/tools/build_map.py ert-millrace-b1

The burst culvert on the hogback's west foot (the world door `ert_millrace`, open with CANAL_OPEN) leads up the old
race's mouth to the gatehouse and the west ledge of Lock A. Chamber A is drained (the blast emptied the race): walk its
bed and the bed's culvert to the eel store. Turn the capstan to FLOOD and the pontoon floats up to the east ledge: the
lock-keeper's cabin and the stair down (design sheet ~/temp/ff-game/cs3/design/site_28.md 4).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import OUT, RACE_B1, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from millrace_common import N, Lock, build_lock, rails  # noqa: E402

NOTE = ("Concept: the dwarves' millrace under the hogback, shut and silted when the Deepmine closed; Nerrick's blast "
        "drained it and burst its culvert open, and its lock levers still work.\n"
        "Distinct: a drained lock basin with a grounded pontoon, an iron rail round its rim and a lock gate in the "
        "upstream wall; the gatehouse's lock drill; an eel store under the basin; the lock-keeper's cabin.\n"
        "Topology: the culvert -> the old race's mouth -> the gatehouse -> the west ledge; LOW: the bed and its culvert "
        "to the eel store; HIGH: the pontoon to the east ledge, the cabin and the stair down to B2.")
W, H = 48, 38
LOCK_A = Lock("A", bed=(18, 5, 25, 10), pontoon=(8, 18, 25), gate=(17, 3), capstan=(12, 5), gauge=(14, 5),
              culverts=[(21, 11), (21, 12), (21, 13), (21, 14)])


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-millrace-b1", "The Millrace B1", W, H, script="earth/millrace_b1.py", place="millrace",
                  exit_to=(OUT, "ert_millrace"))
    g = f.g
    for r in ((10, 5, 34, 11),                                 # the lock room: the west ledge, the basin, the east ledge
              (10, 12, 16, 14), (27, 12, 34, 14),              # the ledges' south bays
              (18, 15, 24, 18),                                # the eel store (under the basin)
              (12, 15, 13, 25), (12, 26, 17, 27),              # the west passage to the gatehouse
              (18, 24, 29, 29),                                # the gatehouse
              (23, 30, 24, H - 1)):                            # the old race's mouth
        g.carve(*r, "-")
    g.carve(31, 26, 34, 28, "_")                               # the silted race end, a nook off the gatehouse
    g.carve(30, 27, 30, 27, "_")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "ert_millrace"} for x in (23, 24)]
    build_lock(f, LOCK_A)
    rails(f, [(17, y) for y in range(5, 11) if y not in (5, 8, 10)] + [(26, y) for y in range(5, 11) if y != 8]
          + [(x, 11) for x in range(17, 27) if x != 21])
    f.deco(cs3("slipway_steps_e"), 17, 5, block=False)
    f.deco(cs3("slipway_steps_e"), 17, 10, block=False)
    f.look(16, 10, "Stone steps lead down off the ledge into the basin.", "At high water they run straight into the race.")
    # the gatehouse board, beside the capstan (the first mechanic's hint, L5)
    f.deco(cs3("rail_signboard", 1, 2), 15, 5, behind_rows=0)
    f.look(15, 6, "LOCK DRILL. Capstan to FLOOD: gate opens, basin fills, pontoon floats.",
           "Capstan to DRAIN: gate shuts, basin empties, walk the bed. Mind the culverts at high water.")
    f.deco(cs3("eel_trap"), 19, 17)
    f.deco(cs3("eel_trap"), 23, 15)
    f.look(22, 18, "Eel traps stacked to the roof of the store, and a salting trough gone green.",
           "The culvert from the basin was the only way the eels came in.")
    f.stairs_down(31, 12, "ert-millrace-b2", "arrival")
    place(f, "barrels", 33, 5)
    f.look(28, 5, "The lock-keeper's log, nailed to the cabin wall:",
           "\"Day the Deepmine shut: race closed by order. I've left the levers greased.\"")
    place(f, "barrel_tipped", 28, 13)
    f.look(25, 25, "The gatehouse of the millrace. Iron hooks for the lock-keepers' coats, all empty.",
           "A worn channel in the floor runs west to the lock.")
    f.look(23, 31, "The race's old mouth, scoured clean by the water that burst through it.",
           "Silt is heaped against the walls to the height of a dwarf.")
    f.look(33, 27, "The race ends here in a silted pool. Shells crunch under your boots.",
           "Something has dug a hole in the silt and filled it again.")
    place(f, "bone_pile", 34, 26)
    f.npcs += [chest(N, "eel_store", 20, 16), chest(N, "cabin", 33, 7)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [23, H - 2], "from_b2": [31, 14]}
    print(f.write_floor("The Millrace B1: the culvert, the gatehouse and the Upper Lock.\n" + NOTE, ents,
                        table=RACE_B1, roots=["from_b2", [20, 16]], backdrop="cave"))


if __name__ == "__main__":
    main()
