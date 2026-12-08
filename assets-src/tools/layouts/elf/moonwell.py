"""The Moonwell Circle (docs/CLASSIC_SITES_PLAN.md 7.1 site 6, cs06; band B2, S4-S6) -> assets-src/maps/elf-moonwell.yaml.

  python3 -I assets-src/tools/layouts/elf/moonwell.py && python3 -I assets-src/tools/build_map.py elf-moonwell

A birch grove on the heath south-east of Elfheim (the world door `elf_moonwell`). The grove path climbs north through
the birches to the Moon Ring: five standing stones carved with the moon's faces and a sixth with a sun, round a well
that is always full. Stepping on the stones' moon steps from the dark moon to the full (M3, an ordered sequence with
a line per step) wakes the stones and drains the well (`CS06_WELL`); its steps lead down to the well cave.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_elf_common import GROVE, OUT, SiteFloor, chest, cs2, place, table_lines  # noqa: E402

N = 6
NOTE = ("Concept: the Moon Ring of Elfheim's old grove circle, a clearing of standing stones hidden in a ring of white "
        "birches, where the moon-watchers walked the stones from the dark moon to the full and the well let them down.\n"
        "Distinct: a sunlit grove of birch glades and a stream under a footbridge; a ring of five moonstones and one "
        "sun stone round a brimming well; the grove circle's shrine with its moon tablet; a toppled watchstone.\n"
        "Topology: the grove path from the world door -> the cross path (the shrine west, the watchstone east) -> the "
        "ring's gap; the five moon steps in order drain the well -> the well cave (elf-moonwell-b1).")
W, H = 52, 40
FW = f"CS{N:02d}_WELL"
WELL = [(25, 5), (26, 5), (25, 6), (26, 6)]
# the stones (column x, top row y; 1x2) and their moon steps, by phase: new, crescent, half, gibbous, full
STONES = [(30, 2), (32, 6), (19, 6), (35, 4), (22, 2)]
STEPS = [(30, 4), (31, 8), (20, 8), (34, 5), (22, 4)]
SUN = (17, 4)
PHASE = ["an empty ring: the moon's dark", "a thin crescent moon", "a half moon, its right side lit",
         "a gibbous moon, nearly round", "a full moon, a filled disc"]


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-moonwell", "The Moonwell Circle", W, H, script="elf/moonwell.py", place="grove",
                  exit_to=(OUT, "elf_moonwell"))
    g = f.g
    # the Moon Ring: a round clearing (its corners left to the birches)
    for x0, y0, x1, y1 in ((18, 2, 36, 8), (16, 3, 38, 7), (17, 2, 37, 8)):
        g.carve(x0, y0, x1, y1, "-")
    for x, y in ((17, 2), (37, 2), (17, 8), (37, 8)):
        g.set(x, y, "W")
    g.carve(25, 9, 26, 9, "_")                                   # the ring's one gap
    g.carve(25, 10, 26, 17, "_")                                 # the grove path
    g.carve(15, 13, 40, 13, "_")                                 # the cross path
    g.carve(8, 12, 14, 15, "-")                                  # the grove circle's shrine
    g.carve(39, 12, 45, 15, "-")                                 # the fallen watchstone's glade
    g.carve(14, 18, 37, 27, "-")                                 # the birch glades, the stream across them
    g.carve(25, 18, 26, 27, "_")
    g.carve(14, 22, 37, 22, "≈")
    g.carve(25, 22, 26, 22, "_")                                 # the footbridge
    g.carve(22, 28, 23, 33, "_")
    g.carve(16, 30, 30, 36, "-")                                 # the last glade by the heath
    g.carve(22, 28, 26, 29, "_")
    g.carve(22, 34, 26, 38, "_")
    g.carve(25, 39, 26, 39, "_")
    for x0, y0, x1, y1 in ((14, 18, 16, 19), (35, 18, 37, 18), (14, 26, 15, 27), (34, 27, 37, 27), (30, 23, 31, 24),
                           (16, 30, 17, 31), (29, 35, 30, 36), (16, 36, 18, 36), (18, 25, 19, 26), (44, 15, 45, 15)):
        g.rect(x0, y0, x1, y1, "W")                              # birch stands breaking the glades' edges
    for x, y in ((17, 19), (36, 26), (17, 34), (29, 31)):
        g.set(x, y, "%")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "elf_moonwell"} for x in (25, 26)]
    # the stones, dormant until the walk is done (a patch draws them awake; they stay solid)
    for k, (x, y) in enumerate(STONES):
        stone = [[f"cs2_moonstones_dormant_0_{k}"], [f"cs2_moonstones_dormant_1_{k}"]]
        f.deco(stone, x, y, behind_rows=0)
        f.patch(f"cs06_stone_{k}", FW, [(x, y), (x, y + 1)], terrain=1,
                objects=[{"type": "deco", "parts": [[f"cs2_moonstones_awake_0_{k}"], [f"cs2_moonstones_awake_1_{k}"]],
                          "x": x, "y": y, "behind_rows": 0}])
        f.inspect.append({"x": x, "y": y + 1, "text": [
            {"condition": FW, "text": ["The carving glows with a still, white light."]},
            {"text": [f"A standing stone carved with {PHASE[k]}.", "A flat stone lies at its foot, worn hollow by feet."]}]})
    for k, (x, y) in enumerate(STEPS):                          # the moon steps: plain, then lit
        f.deco(cs2("moonstep_plain"), x, y, block=False)
        f.patch(f"cs06_step_{k}", FW, [(x, y)], objects=[{"type": "deco", "parts": cs2("moonstep_lit"), "x": x, "y": y,
                                                          "block": False}])
    # CS-2 fix2 (L26): each stone and its step light as the step is taken in order (a display flag per step, cleared
    # on a reset or a map load); the walk's own flag then holds them all lit
    lit = [f"CS{N:02d}_STONE_{k}" for k in range(len(STONES))]
    for k, ((x, y), (sx, sy)) in enumerate(zip(STONES, STEPS)):
        f.patch(f"cs06_lit_stone_{k}", lit[k], [(x, y), (x, y + 1)], terrain=1,
                objects=[{"type": "deco", "parts": [[f"cs2_moonstones_awake_0_{k}"], [f"cs2_moonstones_awake_1_{k}"]],
                          "x": x, "y": y, "behind_rows": 0}])
        f.patch(f"cs06_lit_step_{k}", lit[k], [(sx, sy)],
                objects=[{"type": "deco", "parts": cs2("moonstep_lit"), "x": sx, "y": sy, "block": False}])
    f.sequences.append({"id": "cs06_moon_walk", "cells": [list(c) for c in STEPS], "flag": FW, "stepFlags": lit,
                        "text": ["The full moon's stone hums under your feet, and all five stones answer it.",
                                 "Water drains from the well with a long sigh, and steps show in its side."],
                        "stepText": ["The stone hums under your feet."],
                        "resetText": ["The hum dies away. The stones are silent."]})
    f.deco(cs2("sunstone", 1, 2), *SUN, behind_rows=0)
    f.look(SUN[0], SUN[1] + 1, "This stone bears a sun, not a moon.",
           "No flat stone lies at its foot, and the grass round it grows wild.")
    # the well: brimming and sealed until the walk drains it, then steps down its side (the gate and the transition
    # both need CS06_WELL)
    f.deco(cs2("moonwell_sealed", 2, 2), 25, 5, block=False)
    f.patch("cs06_well_open", FW, WELL, objects=[{"type": "deco", "parts": cs2("moonwell_open", 2, 2), "x": 25, "y": 5,
                                                   "block": False}])
    well_msg = [{"condition": FW, "text": ["The water has sunk away. Steps wind down the well's side into the dark."]},
                {"text": ["A stone well brimming with still water. A full moon shines in it, though the sky above is not night.",
                          "The water is too deep and cold to wade."]}]
    f.gates += [{"x": x, "y": y, "requiredFlag": FW, "permanent": False, "message": well_msg} for x, y in WELL]
    f.transitions += [{"x": x, "y": y, "targetMap": "elf-moonwell-b1", "targetEntrance": "arrival", "requiredFlag": FW}
                      for x, y in WELL]
    place(f, "ruin_column_rune", 28, 7)                         # the lintel stone at the ring's gap
    f.look(28, 8, "A lintel stone stands at the ring's gap, carved with a line of moons from dark to full.",
           "Under them, in worn letters: \"Walk as the Lady walks.\"")
    # the shrine of the grove circle (the moon tablet) and the fallen watchstone
    f.deco(cs2("moon_tablet", 2, 2), 9, 12)
    f.look(9, 13, "An old tablet of the grove circle. Five moons are carved across it: the dark moon, a thin crescent, "
           "the half, the gibbous, the full.", "Beneath: \"From her dark to her fullness the Lady walks, and the well "
           "wakes to her steps.\"")
    f.look(13, 12, "Moss-grown seats circle the tablet. Twelve of them, and one more set apart.",
           "The grove circle met here, and their eldest sat alone.")
    f.deco(cs2("fallen_watchstone", 2, 1), 41, 12)
    for x, y in ((16, 24), (34, 20), (20, 32), (27, 35), (36, 23)):
        f.deco(cs2("birch_tree", 1, 2), x, y, above_rows=1)
    for x, y in ((18, 20), (33, 26), (27, 32)):
        place(f, "mushrooms_glow", x, y)
    f.look(27, 21, "A stream runs off the fells under the birches, clear and cold.",
           "Someone has cut a small moon into the footbridge's rail.")
    f.look(24, 37, "White birches close round the path. Someone has cut a small moon into the nearest bark, long ago.",
           "The path climbs north, deeper into the grove.")
    f.npcs += [chest(N, "shrine", 9, 15), chest(N, "watchstone", 43, 14)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [25, H - 2], "well": [25, 7]}
    print(f.write_floor("The Moonwell Circle: the birch grove and the Moon Ring; the five moon steps.\n" + NOTE, ents,
                        table=GROVE, backdrop="forest"))


if __name__ == "__main__":
    main()
