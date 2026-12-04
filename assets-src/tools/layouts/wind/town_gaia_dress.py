"""Gaia's pass-TD dressing (docs/TOWN_DRESS_PLAN.md): where the new weather-watchers' props stand, by intent.

Each row is (prop id, x, y), the prop's top-left cell (sizes from approved/town/props_td.json). Nothing stands on a
lane, a stair, a footbridge, a door's approach, a transition or an inspect cell's approach; the compiler's map checks
prove reachability and the NPC chokepoints. Placed by town_gaia.py after the theme (town_dress.place).
"""
from __future__ import annotations

# the spring court: the weather-watchers' instruments round the dry channel, a cairn and flags on its lip
COURT = [("gai_barometer", 13, 5), ("gai_vane", 33, 4), ("gai_cairn", 11, 7), ("gai_chimes", 35, 5),
         ("gai_flagline", 22, 10), ("gai_flagline", 27, 10), ("gai_heather", 19, 10), ("gai_cairn", 40, 10),
         ("gai_heather", 14, 4)]
# the loom terrace: the beekeeper's skeps (in place of the crates), the spinner's wheel and fleece, the healer's
# herbs, the shepherd's trough and wool by the fold, a windsock by the footbridge, walls and flags on the lips
LOOM = [("gai_skep", 22, 18), ("gai_skep", 23, 18), ("gai_spinwheel", 15, 17), ("gai_wool", 21, 16),
        ("gai_herbs", 11, 17), ("gai_herbs", 4, 17), ("gai_trough", 39, 14), ("gai_wool", 41, 14),
        ("gai_windsock", 36, 16), ("gai_drystone", 12, 21), ("gai_drystone", 29, 21), ("gai_cairn", 17, 21),
        ("gai_heather", 42, 21), ("gai_cairn", 7, 13), ("gai_flagline", 25, 13), ("gai_heather", 36, 13),
        ("gai_chimes", 23, 15)]
# the mill terrace: millstones by the windmiller and the mill, rope by the ropemaker's, instruments past the gorge
MILL = [("gai_millstone", 9, 27), ("gai_millstone", 17, 28), ("gai_ropecoil", 23, 28), ("gai_cairn", 30, 25),
        ("gai_barometer", 32, 24), ("gai_heather", 29, 29), ("gai_windsock", 37, 25), ("gai_chimes", 48, 27),
        ("gai_flagline", 12, 24), ("gai_heather", 20, 24), ("gai_drystone", 12, 32), ("gai_cairn", 17, 32),
        ("gai_heather", 40, 32)]
# the gate terrace: flags and chimes to greet the traveller, heather by the inn, a windsock and cairn by the gorge
GATE = [("gai_flagline", 14, 35), ("gai_chimes", 19, 35), ("gai_heather", 31, 35), ("gai_heather", 14, 38),
        ("gai_windsock", 47, 38), ("gai_cairn", 46, 36), ("gai_drystone", 27, 35), ("gai_windsock", 35, 37)]

# round 2 (review of the first compile): the court's corners, the terrace lips and the open lawns of every terrace
MORE = [("gai_chimes", 16, 3), ("gai_heather", 33, 7), ("gai_cairn", 38, 7), ("gai_drystone", 41, 10),
        ("gai_heather", 14, 13), ("gai_drystone", 18, 13), ("gai_cairn", 30, 13), ("gai_flagline", 9, 13),
        ("gai_cairn", 5, 24), ("gai_heather", 16, 24), ("gai_drystone", 21, 24), ("gai_flagline", 24, 24),
        ("gai_herbs", 33, 28), ("gai_wool", 29, 26), ("gai_cairn", 38, 28), ("gai_heather", 10, 35),
        ("gai_cairn", 24, 35), ("gai_flagline", 20, 35), ("gai_heather", 46, 38), ("gai_drystone", 19, 38),
        ("gai_herbs", 15, 37), ("gai_cairn", 11, 44), ("gai_heather", 22, 44), ("gai_drystone", 25, 44)]

ROWS = COURT + LOOM + MILL + GATE + MORE
