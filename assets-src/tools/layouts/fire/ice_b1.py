"""Ice Cavern B1 (docs/WORLD_PLAN.md 4.4, stage S16; FIR-D2) -> assets-src/maps/ice-cavern-b1.yaml.

  python3 -I assets-src/tools/layouts/fire/ice_b1.py && python3 -I assets-src/tools/build_map.py ice-cavern-b1

The mouth opens south (WORLD 4.4: below the cliff rows) into a hall of frozen pillars. Two branches leave it: north,
the cutters' road winds up to the stair chamber (the way down) and its blind cutters' alcove, with a branch off the
road down to the meltwater pool (a chest, a dead-end drain); west through a gully to the frozen fall's grotto (a chest,
and a dead-end spur). Pass S1 (S1-4c, docs/STEPS_FF1_PLAN.md 4.2): the road at FF1's length (B1-B3: the mouth to the
eye 236-320 steps, the clear 377-509, 14+ chests), chance 8/256; the chests sit close by the ways. Two pockets of the floor are
cut off from the hall: the west pocket and the north-east pocket are reached only by breaking through B2's cracked
ice (the hot spring under it throws you up a meltwater spout), and each has a stair back down to B2's arrival (the
west one also holds a chest).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ice_common import DONE, Floor, chest, talk  # noqa: E402

NOTE = ("Concept: a cavern of blue ice under the Frost Hollow, where meltwater from a hot seam far below freezes again "
        "on the way up, and a guild of ice-cutters once quarried the clear ice for the lake town's cellars.\n"
        "Distinct: a hall of frost-whitened pillars with three branches and a frozen fall at the end of one; "
        "cracked ice over a hot spring that, when it gives way, throws you up a meltwater spout into a sealed pocket "
        "of the floor above, with a stair back down as the only way out; an old ice-cutter who still works the "
        "shelf that hides the true stair.\n"
        "Topology: B1 (stair down) -> B2 (one-way pits, the cracked cells, up to B1's two pockets, each with a "
        "stair down to B2's arrival); B2 -> B3 by the stair behind the ice shelf (opened on FIR_D2_SHELF); B3 boss north-east of the "
        "arrival.")
W, H = 48, 40
GATE = (19, 20)                          # the bottom-row exit cells, out of the south mouth to the Frost Hollow


def build() -> Floor:
    f = Floor("ice-cavern-b1", "Ice Cavern B1", W, H)
    g = f.g
    g.rect(GATE[0], 35, GATE[1], H - 1, "-")   # the mouth, up from the hollow
    g.rect(12, 22, 27, 34, "-")          # the hall of frozen pillars
    g.rect(15, 30, 24, 33, "+")          # a sheet of clear ice before the mouth
    # north branch (pass S1, S1-4c: FF1's length): the cutters' road winds up to the stair chamber
    g.rect(19, 17, 20, 21, "-")
    g.rect(19, 17, 41, 18, "-")
    g.rect(40, 11, 41, 16, "-")
    g.rect(10, 11, 41, 12, "-")
    g.rect(10, 6, 11, 10, "-")
    g.rect(10, 6, 13, 7, "-")
    g.rect(42, 11, 43, 11, "_")          # a snow-choked notch at the road's east bend (a dead end)
    g.rect(14, 2, 25, 7, "-")            # the stair chamber
    g.rect(12, 4, 12, 5, "_")            # the cutters' alcove beside its door (a dead end)
    g.rect(8, 26, 11, 27, "-")           # west branch: the gully ...
    g.rect(2, 23, 7, 31, "-")            # ... to the frozen fall's grotto
    g.rect(4, 24, 6, 26, "≈")            # the pool under the fall
    g.rect(8, 30, 9, 30, "_")            # a snow-choked spur off the grotto (a dead end)
    g.rect(31, 19, 32, 20, "-")          # east branch, off the road down to the meltwater pool
    g.rect(31, 21, 38, 30, "-")          # the pool chamber
    g.rect(33, 23, 36, 27, "≈")          # the meltwater pool
    g.rect(39, 29, 41, 29, "_")          # the drain below it (a dead end)
    g.rect(2, 34, 7, 37, "+")            # the west pocket (the pit from B2's west lands here)
    g.rect(42, 2, 46, 8, "+")            # the north-east pocket (the pit from B2's east)
    g.faces(2)
    f.stairs_down(20, 3, "ice-cavern-b2", "arrival")
    f.stairs_down(3, 35, "ice-cavern-b2", "arrival")         # the west pocket's only way out, back down
    f.stairs_down(44, 3, "ice-cavern-b2", "arrival")         # the north-east pocket's
    f.transitions += [{"x": x, "y": H - 1, "targetMap": "overworld", "targetEntrance": "fir_ice"} for x in GATE]
    for x, y in ((14, 24), (25, 24), (14, 28), (25, 28), (17, 26), (22, 26)):
        f.pillar(x, y)
    f.floe(2, 28)
    f.floe(37, 22)
    f.floe(23, 5)
    f.deco([["skulls"]], 15, 2)
    f.deco([["fallen_l", "fallen_r"]], 12, 33)
    f.npcs += [
        chest("b1_grotto_sword", "flame_sword", "a Flame Sword", 7, 28),
        chest("b1_pool", "ether", "an Ether", 33, 21),
        chest("b1_pocket", "cabin", "a Cabin", 7, 37),
        chest("b1_alcove", "soft", "a Soft", 12, 4),                 # pass S1 (S1-4c): FF1's size, more chests
        chest("b1_notch", "potion", "a Potion", 43, 11),
        chest("b1_pocket_east_shield", "ice_shield", "an Ice Shield", 46, 8),   # pass CG-2 (C7): FF1's Ice Cave B1
        {"id": "fir_d2_cutter", "sprite": "farmer", "tint": "#c8dcec", "x": 18, "y": 33, "dialog": talk(
            (DONE, ["Ice-cutter Brannoc: The cold has gone out of the deep ice. You did that, didn't you? The whole "
                    "cavern sighed an hour ago, like a sleeper turning over."]),
            (None, ["Ice-cutter Brannoc: Mind the white ice below. Where it is crazed like an old plate, it won't "
                    "hold a cat. My brother went through it once, and the hot spring under it spat him straight up "
                    "into a hole on this floor he'd never seen.",
                    "The stair you'll find is not the end of it. My father hid the last stair behind a shelf of ice "
                    "on the lower floor, to keep the quarry to ourselves. Old Hesk still sits by it."]))},
    ]
    return f


def main() -> None:
    f = build()
    inspect = [{"x": 5, "y": 22, "text": [
        "A waterfall hangs frozen from the roof, every ripple stopped. Behind the ice, something pale and round "
        "seems to watch you, then is gone."]}]
    print(f.write("b1", "Ice Cavern B1: a hall of frozen pillars with three branches; two sealed pockets.\n" + NOTE,
                  {"arrival": [GATE[0], H - 3], "down": [20, 5], "pocket_w": [6, 35], "pocket_e": [43, 6]},
                  extra={"inspect": inspect}, roots=["pocket_w", "pocket_e"]))


if __name__ == "__main__":
    main()
