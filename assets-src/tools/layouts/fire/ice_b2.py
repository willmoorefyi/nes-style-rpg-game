"""Ice Cavern B2 (docs/WORLD_PLAN.md 4.4, stage S16; FIR-D2; playtest fix 4) -> assets-src/maps/ice-cavern-b2.yaml.

  python3 -I assets-src/tools/layouts/fire/ice_b2.py && python3 -I assets-src/tools/build_map.py ice-cavern-b2

A field of sheet ice in three bands (south, middle, north), split by two ridges of ice rock with necks between them.
Thin ice (a thin-ice prop over the sheet ice, CS-L192) does not hold: whoever steps on it falls through into the deep
water and is washed into a sealed pocket of B3 below (west of x 22 the west pocket, east of it the east one), whose
stair climbs back up to this floor's arrival (CS-L191). The direct necks are thin; the safe ones are far round, at
opposite ends (the south ridge's west, the north ridge's east; pass S1-4c). The north band ends at the ice shelf, a
slab of old grey ice in the wall with the hidden stair hall behind it: striking the shelf (its talk-only target
`fir_d2_shelf`; CS-L330: Hesk the ice-cutter is gone, Brannoc on B1 gives the clue) plays `fir_d2_shelf`, which sets
FIR_D2_SHELF, and the patch `fir_d2_shelf` turns the shelf's cells into a carved passage for
good. Five chests: three in the field's blind spurs, one in the stair hall, one in the arrival room.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ice_b1 import NOTE  # noqa: E402
from ice_common import SHELF, Floor, chest, place  # noqa: E402

W, H = 44, 40
SHELF_CELLS = [(x, y) for y in (7, 8, 9) for x in (20, 21)]     # the ice shelf: the wall between the hall and the band
SHELF_AT = (20, 9)                       # CS-L330: the shelf's talk-only target (its west face cell)
NECK_CRACKS = [(x, y) for x0 in (5, 20) for x in (x0, x0 + 1) for y in (14, 15, 16)]      # the north ridge's thin necks
NECK_CRACKS += [(x, y) for x0 in (10, 22) for x in (x0, x0 + 1) for y in (21, 22, 23)]    # the south ridge's
LOOSE_CRACKS = [(9, 26), (13, 24), (15, 19), (29, 19), (33, 12), (27, 11), (12, 27)]
SPLIT = 22                               # thin ice west of this x drops to B3's west pocket, the rest to its east one


def build() -> Floor:
    f = Floor("ice-cavern-b2", "Ice Cavern B2", W, H, "fire/ice_b2.py")
    g = f.g
    g.rect(16, 3, 25, 6, "-")            # the hidden stair hall, behind the shelf
    g.rect(4, 10, 39, 13, "+")           # the north band
    g.rect(40, 11, 42, 11, "_")          # its east alcove (a dead end)
    # pass S1 (S1-4c): the safe necks lie at the far ends, one west, one east, so the safe way snakes the whole field
    for x0 in (5, 20, 38):               # the north ridge's necks: the east one safe, the others thin
        g.rect(x0, 14, x0 + 1, 16, "+")
    g.rect(4, 17, 39, 20, "+")           # the middle band
    g.rect(40, 18, 42, 18, "_")          # its east spur (a dead end)
    for x0 in (4, 10, 22):               # the south ridge's necks: the west one safe, the others thin
        g.rect(x0, 21, x0 + 1, 23, "+")
    g.rect(4, 24, 39, 28, "+")           # the south band
    g.rect(1, 26, 3, 26, "_")            # its west spur (a dead end)
    g.rect(16, 29, 17, 32, "-")          # the way up from the arrival room
    g.rect(13, 33, 27, 37, "-")          # the arrival room
    g.faces(2)
    f.stairs_up(22, 31, "ice-cavern-b1", "down")             # back up to B1's stair chamber
    f.stairs_down(20, 3, "ice-cavern-b3", "arrival")         # the true way down, behind the shelf
    f.thin_ice(NECK_CRACKS + LOOSE_CRACKS, lambda x, y: ("ice-cavern-b3", "pocket_w" if x < SPLIT else "pocket_e"))
    for x, y in ((10, 17), (26, 17), (33, 25), (14, 11), (31, 25)):
        f.column(x, y)                   # ice columns standing in the field (CS-L190: no wall blocks in a band)
    f.prop("frozen_bones", 6, 27, 2, 1)
    f.prop("snow_drift", 42, 11)
    f.prop("snow_drift", 1, 26)
    f.prop("cutter_bucket", 24, 10)
    f.prop("cutter_lamp", 25, 10, 1, 2)
    f.prop("ice_blocks", 26, 36)
    f.prop("cutter_sledge", 14, 36, 2, 1)
    place(f, "frozen_knight", 24, 35)
    place(f, "ice_shards", 19, 36)
    place(f, "skull", 24, 6)
    f.npcs += [
        chest("b2_alcove", "phoenix_down", "a Phoenix Down", 41, 11),
        chest("b2_spur", "opal_armlet", "an Opal Armlet", 42, 18),
        chest("b2_south", "hi_potion", "a Hi-Potion", 2, 26),
        chest("b2_hall", "ice_brand", "an Ice Brand", 17, 5),
        chest("b2_arrival", "potion", "a Potion", 13, 33),          # pass S1 (S1-4c): the original's size, more chests
        # CS-L330 (classic playtest 2026-12-12, rule 44): Hesk the ice-cutter no longer sits here. The shelf itself
        # answers (a talk-only target on its west cell, gone once it breaks); Brannoc in B1's arrival room tells
        # where to strike.
        {"id": "fir_d2_shelf", "sprite": "none", "x": SHELF_AT[0], "y": SHELF_AT[1], "hideIf": SHELF,
         "cutscene": {"id": "fir_d2_shelf", "onceFlag": SHELF},
         "dialog": ["A shelf of old grey ice, smoother than the rest. When you knock, it rings hollow."]},
    ]
    return f


def main() -> None:
    f = build()
    f.prop("ice_shelf", 20, 8, 2, 2, on_wall=True)
    f.prop("icicles", 17, 8, 1, 2, on_wall=True)
    f.prop("icicles", 27, 8, 1, 2, on_wall=True)
    f.prop("pick_rack", 26, 31, 1, 2, on_wall=True)
    for x in (20, 21):                   # CS-L330: (20, 9) is also the shelf's talk target, which wins until it breaks
        f.inspect.append({"x": x, "y": 9, "text": [
            {"condition": SHELF, "text": ["The broken shelf's edges are sharp and clean, cut by a skilled hand."]},
            {"text": ["A shelf of old grey ice, smoother than the rest. When you knock, it rings hollow."]}]})
    f.look(6, 27, "Bones half sunk in the ice, a rusted pick by the skull.",
           "The ice round them is dark and thin. Whoever this was went through it once and came back, and the "
           "second time did not.")
    f.patch("fir_d2_shelf", SHELF, SHELF_CELLS, ground="-")
    print(f.write_ice("b2", "Ice Cavern B2: three bands of sheet ice and thin ice; the true stair hides behind the "
                            "ice shelf.\n" + NOTE,
                      {"arrival": [22, 33], "down": [20, 5]},
                      extra={"canSave": False}, roots=["down"]))


if __name__ == "__main__":
    main()
