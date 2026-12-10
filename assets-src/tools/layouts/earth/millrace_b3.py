"""Nerrick's Millrace B3, the Lower Gallery and Gravemaw's den (docs/CLASSIC_SITES_PLAN.md 7.1 site 28, cs28; band
B4) -> assets-src/maps/ert-millrace-b3.yaml.

  python3 -I assets-src/tools/layouts/earth/millrace_b3.py && python3 -I assets-src/tools/build_map.py ert-millrace-b3

The spillway lands in a splash pool beside Lock D, still full. Its pontoon floats to the den's ledge, where Gravemaw
dug up through the old graves (the boss on the den's one way in); drain D and the bed's culvert leads to the miners'
stranded gallery, where the lanterns burned out forty years ago. The way home is the hatch ladder up to B2 (it falls
shut behind you) (design sheet ~/temp/ff-game/cs3/design/site_28.md 4).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import RACE_B3, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from millrace_common import N, Lock, build_lock, rails  # noqa: E402

NOTE = ("Concept: the lowest gallery of the race, where a miners' gang was cut off when the Deepmine shut and a great "
        "grey hyenadon has since dug in from the graves below.\n"
        "Distinct: the spillway's splash pool; Lock D still brimming; the den of bones on its far ledge; the miners' "
        "gallery with its burned-out lanterns and their forty tally marks; the hatch ladder up.\n"
        "Topology: the spillway's foot -> the landing; D HIGH: the pontoon -> Gravemaw -> the den; D drained: the bed's "
        "culvert -> the miners' gallery; the hatch ladder up to B2 (one way).")
W, H = 44, 34
LOCK_D = Lock("D", bed=(17, 4, 28, 10), pontoon=(4, 17, 28), gate=(16, 2), capstan=(10, 4), gauge=(12, 4),
              base_high=True, culverts=[(22, 11), (22, 12), (22, 13), (22, 14)])
BOSS = (30, 4)
HATCH = (14, 4)
OUTFALL = (7, 2)                # the spillway's arch on the north face; its splash pool below it (CS-L112)


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-millrace-b3", "The Millrace B3", W, H, script="earth/millrace_b3.py", place="millrace",
                  exit_to=("overworld", "ert_millrace"))
    g = f.g
    for r in ((6, 4, 29, 12),                                  # the landing, Lock D and its rails
              (6, 13, 12, 16),                                 # the splash pool's bay
              (31, 4, 37, 12),                                 # Gravemaw's den
              (15, 15, 30, 18)):                               # the miners' stranded gallery
        g.carve(*r, "-")
    for x in range(16, 30):
        for y in (11, 12, 13, 14):
            g.set(x, y, "W")
    g.set(*BOSS, "-")
    g.faces(2)
    build_lock(f, LOCK_D)
    rails(f, [(16, y) for y in range(4, 11) if y not in (4, 10)] + [(29, y) for y in range(4, 11) if y != 4])
    f.deco(cs3("slipway_steps_e"), 16, 10, block=False)
    f.deco(cs3("slipway_steps_e"), 16, 4, block=False)
    # the spillway's outfall (playtest fix 2026-12-09, CS-L112): an arch in the landing's north wall, pouring into a
    # stone-rimmed splash pool; the party lands south of the pool
    f.wall(cs3("spillway_outfall", 2, 2), *OUTFALL)
    f.deco(cs3("splash_pool", 2, 2), OUTFALL[0], OUTFALL[1] + 2)
    f.look(OUTFALL[0] + 2, OUTFALL[1] + 3, "The spillway pours out of an arch in the wall into a splash pool, its rim worn to glass.",
           "There is no climbing back up it.")
    f.look(OUTFALL[0] - 1, OUTFALL[1] + 3, "The splash pool churns white. Somewhere far above, Lock C drains into it.")
    place(f, "bone_pile", 8, 15)                               # the old bay: the pool's overflow left the drowned here
    place(f, "barrel_tipped", 11, 14)
    f.wall(cs3("ladder_to_trapdoor", 1, 2), HATCH[0], 2)
    f.transitions.append({"x": HATCH[0], "y": HATCH[1], "targetMap": "ert-millrace-b2", "targetEntrance": "hatch"})
    g.set(*HATCH, "+")                                         # the ladder's foot (drawn cells: the way up)
    g.set(HATCH[0] + 1, HATCH[1], "+")
    f.look(15, 4, "A ladder up to a trapdoor. It lifts when you push.", "A counterweight hangs beside it: it falls shut behind you.")
    f.boss(*BOSS, ["gravemaw", "hyenadon", "hyenadon"], "Gravemaw heaves up out of its burrow!")
    f.look(36, 11, "Bones, and a burrow going down into older bones.", "The dwarves named it for what it eats.")
    place(f, "bone_pile", 34, 11)
    place(f, "skull", 36, 4)
    f.wall(cs3("miners_lanterns", 2, 1), 18, 14)
    f.wall(cs3("miners_lanterns", 2, 1), 25, 14)
    f.look(20, 15, "Scratched on the wall under the lanterns, a last tally:",
           "\"We hear the water above. Someone, drain the lock.\"")
    f.npcs += [chest(N, "gallery", 17, 17), chest(N, "gallery_end", 29, 17, last=True), chest(N, "den", 35, 6, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"chute_foot": [8, 6], "cs28_anchor_beastmaster": [33, 8], "cs28_anchor_dancer": [23, 17]}
    print(f.write_floor("The Millrace B3: the lower gallery, Lock D and Gravemaw's den.\n" + NOTE, ents,
                        table=RACE_B3, roots=["chute_foot", "cs28_anchor_beastmaster", "cs28_anchor_dancer"], backdrop="cave"))


if __name__ == "__main__":
    main()
