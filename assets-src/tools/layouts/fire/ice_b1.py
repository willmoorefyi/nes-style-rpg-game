"""Ice Cavern B1 (docs/WORLD_PLAN.md 4.4, stage S16; FIR-D2; playtest fix 4) -> assets-src/maps/ice-cavern-b1.yaml.

  python3 -I assets-src/tools/layouts/fire/ice_b1.py && python3 -I assets-src/tools/build_map.py ice-cavern-b1

The mouth opens south (WORLD 4.4: below the cliff rows) into a hall of ice columns, where Brannoc the ice-cutter
stands by his sledge. Two branches leave it: north, the cutters' road winds up to the stair chamber (the way down, cut
into the ice) and its blind cutters' alcove, with a branch off the road down to the meltwater pool (a chest, a
dead-end drain); west through a gully to the frozen fall's grotto (a chest, and a dead-end spur). Pass S1 (S1-4c,
docs/STEPS_ORIG_PLAN.md 4.2): the road at the original's length (B1-B3: the mouth to the eye 236-320 steps, the clear 377-509,
14+ chests), chance 8/256; the chests sit close by the ways. Playtest fix 4 (CS-L191): B1's two sealed pockets moved
down to B3, where B2's thin ice drops you (a fall through ice goes down, never up).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ice_common import DONE, Floor, chest, place, talk  # noqa: E402

NOTE = ("Concept: a natural cavern of blue ice under the Rime Hollow, where meltwater from a hot seam far below "
        "freezes again on the way up, and a guild of ice-cutters once quarried the clear ice for the lake town's "
        "cellars.\n"
        "Distinct: a hall of ice columns with three branches and a frozen fall at the end of one; the cutters' tools "
        "left where they dropped them; thin ice over the deep water of B2 that drops whoever breaks it into a sealed "
        "pocket of B3, with a stair back up as the only way out; an old ice-cutter in white furs who still keeps the "
        "shelf that hides the true stair.\n"
        "Topology: B1 (stair down) -> B2 (one-way drops through the thin ice into B3's two pockets, each with a stair "
        "up to B2's arrival); B2 -> B3 by the stair behind the ice shelf (opened on FIR_D2_SHELF); B3 boss north-east "
        "of the arrival.")
W, H = 48, 40
GATE = (19, 20)                          # the bottom-row exit cells, out of the south mouth to the Frost Hollow


def build() -> Floor:
    f = Floor("ice-cavern-b1", "Ice Cavern B1", W, H, "fire/ice_b1.py")
    g = f.g
    g.rect(GATE[0], 35, GATE[1], H - 1, "-")   # the mouth, up from the hollow
    g.rect(12, 22, 27, 34, "-")          # the hall of ice columns
    g.rect(15, 30, 24, 33, "+")          # a sheet of clear ice before the mouth
    # north branch (pass S1, S1-4c: the original's length): the cutters' road winds up to the stair chamber
    g.rect(19, 17, 20, 21, "-")
    g.rect(19, 17, 41, 18, "-")
    g.rect(40, 11, 41, 16, "-")
    g.rect(10, 11, 41, 12, "-")
    g.rect(10, 6, 11, 10, "-")
    g.rect(10, 6, 13, 7, "-")
    g.rect(42, 11, 43, 11, "_")          # a snow-choked notch at the road's east bend (a dead end)
    g.rect(14, 3, 25, 7, "-")            # the stair chamber
    g.rect(12, 4, 12, 5, "_")            # the cutters' alcove beside its door (a dead end)
    g.rect(8, 26, 11, 27, "-")           # west branch: the gully ...
    g.rect(2, 23, 7, 31, "-")            # ... to the frozen fall's grotto
    g.rect(4, 24, 6, 26, "≈")            # the pool under the fall
    g.rect(8, 30, 9, 30, "_")            # a snow-choked spur off the grotto (a dead end)
    g.rect(31, 19, 32, 20, "-")          # east branch, off the road down to the meltwater pool
    g.rect(31, 21, 38, 30, "-")          # the pool chamber
    g.rect(33, 23, 36, 27, "≈")          # the meltwater pool
    g.rect(39, 29, 41, 29, "_")          # the drain below it (a dead end)
    g.faces(2)
    f.stairs_down(19, 3, "ice-cavern-b2", "arrival")
    f.transitions += [{"x": x, "y": H - 1, "targetMap": "overworld", "targetEntrance": "fir_ice"} for x in GATE]
    for x, y in ((14, 23), (25, 23), (14, 27), (25, 27), (17, 25), (22, 25)):
        f.column(x, y)
    # the cutters' things (rule 7): the sledge and the stacked blocks in the hall, the tools on the walls
    f.prop("cutter_sledge", 12, 33, 2, 1)
    f.prop("ice_blocks", 26, 33)
    f.prop("cutter_lamp", 21, 22, 1, 2)
    f.prop("ice_blocks", 24, 6)
    f.prop("ice_blocks", 15, 6)
    f.prop("snow_drift", 9, 30)
    f.prop("snow_drift", 41, 29)
    place(f, "ice_spire", 2, 29)
    place(f, "ice_shards", 37, 21)
    place(f, "frozen_knight", 38, 23)
    place(f, "ice_shards", 30, 17)
    f.npcs += [
        chest("b1_grotto_sword", "flame_sword", "a Flame Sword", 7, 28),
        chest("b1_pool", "ether", "an Ether", 33, 21),
        chest("b1_alcove", "soft", "a Soft", 12, 4),                 # pass S1 (S1-4c): the original's size, more chests
        chest("b1_notch", "potion", "a Potion", 43, 11),
        {"id": "fir_d2_cutter", "sprite": "ice_cutter_brannoc", "x": 18, "y": 33, "dialog": talk(
            (DONE, ["Ice-cutter Brannoc: The cold has gone out of the deep ice. You did that, didn't you? The whole "
                    "cavern sighed an hour ago, like a sleeper turning over."]),
            (None, ["Ice-cutter Brannoc: Mind the dark ice on the floor below. Where it is crazed like an old plate, "
                    "it won't hold a cat. My brother went through it once and came up in a sealed hole a floor down. "
                    "He climbed the old stair out, white as a ghost.",
                    "The stair you'll find is not the end of it. My father hid the last stair behind a shelf of ice "
                    "on the lower floor, to keep the quarry to ourselves. Knock and it rings hollow. Strike it two "
                    "hand-widths from the floor, where the grey turns white."]))},   # CS-L330: Hesk's clue, here
    ]
    return f


def faces_props(f: Floor) -> None:
    """The wall pieces, once the faces are drawn: the frozen fall over the grotto's pool, the tool rack by the stair
    chamber's door, icicles in the hall."""
    f.prop("frozen_fall", 4, 21, 2, 2, on_wall=True)
    f.prop("pick_rack", 17, 1, 1, 2, on_wall=True)
    f.prop("icicles", 22, 1, 1, 2, on_wall=True)
    f.prop("icicles", 13, 20, 1, 2, on_wall=True)
    f.prop("icicles", 26, 20, 1, 2, on_wall=True)


def main() -> None:
    f = build()
    faces_props(f)
    f.look(4, 22, "A waterfall hangs frozen from the roof, every ripple stopped.",
           "Behind the ice, something pale and round seems to watch you, then is gone.")
    f.look(5, 22, "A waterfall hangs frozen from the roof, every ripple stopped.",
           "Behind the ice, something pale and round seems to watch you, then is gone.")
    f.look(17, 2, "The cutters' rack: picks, tongs and a long two-man saw.",
           "Scratched on the frame: \"HESK. BRANNOC. ORM. Last shift.\"")
    print(f.write_ice("b1", "Ice Cavern B1: a hall of ice columns with three branches.\n" + NOTE,
                  {"arrival": [GATE[0], H - 3], "down": [20, 5]}))


if __name__ == "__main__":
    main()
