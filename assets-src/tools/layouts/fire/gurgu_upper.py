"""Gurgu Volcano B1 and B2 (docs/WORLD_PLAN.md 4.4, stage S15; FIR-D1), original layouts -> assets-src/maps/gurgu-b1.yaml,
gurgu-b2.yaml.

  python3 -I assets-src/tools/layouts/fire/gurgu_upper.py && python3 -I assets-src/tools/build_map.py gurgu-b1 gurgu-b2

  gurgu-b1  the caldera rim: a walk all the way round a sheer crater of rock, entered from the volcano's south flank
            up a doubling passage; two stairs down on opposite sides of the rim (east to B2's arrival, west to B2's
            west landing); a lava seam crosses the north arc (the south arcs reach both stairs dry); five blind
            fumarole spurs and two passage niches with chests
  gurgu-b2  the upper lava gallery, a hairpin: its north reach runs west from the east landing, bends at the west
            landing and comes back east as the south reach; four lava streams cross the reaches from wall to wall,
            each with one ford of bare stone; the south reach's east stair goes on down to B3's north gallery, the
            west stair at the bend drops into B3's sealed forge; six blind side cuts and a notch, each with a chest

Pass S1 (S1-4c, docs/STEPS_ORIG_PLAN.md 4.2): the floors at the original's size (B1-B5: cells >= 2,802, 33+ chests, the mouth to
the queen 302-408 steps, the clear 929-1,257), chance 8/256; blind cuts end at the new chests (consumables only).

Classic pass tranche C (CS-L261, CS-L262): ClassicFloor (gurgu_common.Floor); the north spurs start on row 3 (a wall
top over a 2-row face above them), so their chests stand one row lower (the pin fixtures' `moved`).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
from common import polygon_mask  # noqa: E402
from gurgu_common import LAVA, UPPER, Floor, chest, place  # noqa: E402,F401
from gurgu_lava import dry_crossing, ford_stream, limit_runs, pool, stream  # noqa: E402

SCRIPT = "fire/gurgu_upper.py"


def octagon(x0: int, y0: int, x1: int, y1: int, cut: int) -> list[tuple[int, int]]:
    """An octagon on the cell box [x0, x1) x [y0, y1) with corners cut by `cut` cells (polygon_mask points)."""
    return [(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut), (x1 - cut, y1), (x0 + cut, y1),
            (x0, y1 - cut), (x0, y0 + cut)]


# ════════════════════════════ B1: the caldera rim ════════════════════════════
b1 = Floor("gurgu-b1", "Gurgu Volcano B1", 58, 46, SCRIPT)
g = b1.g
outer = polygon_mask(g.w, g.h, octagon(3, 6, 55, 34, 6))
inner = polygon_mask(g.w, g.h, octagon(7, 10, 51, 30, 4))
for y in range(g.h):
    for x in range(g.w):
        if outer[y][x] and not inner[y][x]:
            g.set(x, y, "-")                     # the rim walk round the crater (the crater stays rock)
g.carve(28, 34, 29, 37)                          # the south flank passage, down from the rim ...
g.carve(22, 37, 29, 38)                          # ... west under the crater's foot ...
g.carve(22, 39, 23, 40)
g.carve(22, 41, 42, 42)                          # ... and back east ...
g.carve(41, 43, 42, 45)                          # ... out to the overworld
g.carve(19, 37, 21, 37)                          # a blind niche at the passage's west turn
g.carve(43, 41, 45, 41)                          # a blind niche at its east turn
g.carve(55, 18, 56, 21)                          # the east stair's niche
g.carve(1, 19, 2, 22)                            # the west stair's niche (one row lower: the rim is not a mirror)
stream(g, 28, 6, 11, 101, widths=(2, 3, 4), only="-")   # the lava seam across the north arc (CS-L280: it meanders)
pool(g, 44, 7, 47, 10, 102, only="-")              # a lava weep in the north-east bend
limit_runs(g, 103)
for x, y0, y1 in [(24, 3, 6), (12, 3, 6), (40, 3, 6)]:
    g.carve(x, y0, x, y1)                        # three north fumarole spurs (blind)
for x, y0, y1 in [(10, 34, 41), (48, 34, 41)]:
    g.carve(x, y0, x, y1)                        # the south-west and south-east spurs (blind)
g.faces(2)
b1.stairs_down(55, 18, "gurgu-b2", "arrival")      # entered from the niche's south end; leads down at row 19
b1.stairs_down(1, 19, "gurgu-b2", "west")
b1.transitions += [{"x": x, "y": 45, "targetMap": "overworld", "targetEntrance": "fir_volcano"} for x in (41, 42)]
for x in (20, 38):
    place(b1, "brazier_tall", x, 31)               # the cult's braziers at the crater's foot
b1.prop("scorched_bones", 5, 25, 2, 1)
b1.prop("basalt_stack", 51, 23, 2, 2)
for x in (23, 13, 41):
    b1.prop("fumarole", x, 6)                      # the spurs' vents breathe out onto the rim
b1.look(28, 33, "Below the rim the crater falls away into dark rock. Far down, something glows like an eye half shut.",
        "Warm air rises from it and smells of iron.")
for pid, x, y in [("magma_mound", 12, 8), ("obsidian_spire", 47, 5), ("brazier_tall", 30, 40), ("wall_torch", 43, 5),
                  ("lava_vent", 47, 32), ("bone_pile", 52, 27)]:
    place(b1, pid, x, y)                           # the AR props (moved from props_ar_dress/gurgu.py, CS-L263)
b1.npcs += [
    chest("rim_north", "ether", "an Ether", 24, 3),
    chest("rim_northwest_gauntlet", "silver_gauntlet", "a Silver Gauntlet", 12, 3),
    chest("rim_southwest", "phoenix_down", "a Phoenix Down", 10, 41),
    chest("rim_northeast", "hi_potion", "a Hi-Potion", 40, 3),              # pass S1 (S1-4c): the original's size, more chests
    chest("rim_southeast", "soft", "a Soft", 48, 41),
    chest("flank_west", "potion", "a Potion", 19, 37),
    chest("flank_east", "antidote", "an Antidote", 45, 41),
]
b1.write_gurgu("Gurgu Volcano B1: the caldera rim, walked round a sheer crater; stairs down on its east and west sides.",
               {"arrival": [41, 43], "down": [54, 20], "west": [3, 21]}, table=UPPER, bg="fire_temple")

# ════════════════════════════ B2: the upper lava gallery ════════════════════════════
b2 = Floor("gurgu-b2", "Gurgu Volcano B2", 64, 34, SCRIPT)
g = b2.g
g.carve(4, 11, 57, 14)                           # the gallery's north reach, west from the east landing ...
g.carve(4, 15, 9, 19)                            # ... round its west bend ...
g.carve(4, 20, 57, 24)                           # ... and its south reach, back east
g.carve(54, 6, 57, 10)                           # the east landing (from B1's east stair)
g.carve(5, 6, 8, 10)                             # the west landing (from B1's west stair)
g.carve(58, 22, 59, 24)                          # the stair down to B3's north gallery (entered from row 24)
g.carve(5, 25, 7, 27)                            # the stair down into B3's forge, round its east side
g.carve(5, 25, 6, 26)
STREAMS = [(24, 12, 11, 14), (40, 13, 11, 14), (20, 22, 20, 24), (36, 21, 20, 24)]
FORDS = [ford_stream(g, x, y0, y1, ford, 201 + i) for i, (x, ford, y0, y1) in enumerate(STREAMS)]
limit_runs(g, 205, keep={c for f in FORDS for c in f})   # four lava streams across the reaches, wall to wall,
for (x, _, y0, y1), f in zip(STREAMS, FORDS):           # ragged (CS-L280), each crossed dry only at its stone ford
    box = (x - 6, y0, x + 7, y1)
    assert dry_crossing(g, (x - 6, y0), (x + 7, y0), box), f"gurgu-b2: the ford at x {x} is shut"
    for c in f:
        g.set(*c, "W")
    assert not dry_crossing(g, (x - 6, y0), (x + 7, y0), box), f"gurgu-b2: the stream at x {x} has a dry way round"
    for c in f:
        g.set(*c, "-")
for x, y0, y1 in [(18, 3, 10), (30, 3, 10), (46, 3, 10)]:
    g.carve(x, y0, x, y1)                        # three north side cuts (blind)
for x, y0, y1 in [(14, 25, 31), (30, 25, 31), (46, 25, 31)]:
    g.carve(x, y0, x, y1)                        # three south side cuts (blind)
g.carve(2, 17, 3, 17)                            # a blind notch in the west bend
g.carve(52, 3, 52, 10)                           # a fourth north side cut (pass CG-2: the Giant Sword)
g.faces(2)
b2.stairs_up(55, 4, "gurgu-b1", "down")
b2.stairs_up(6, 4, "gurgu-b1", "west")
b2.stairs_down(58, 22, "gurgu-b3", "arrival")      # walked into from the south (row 24), as every stair down
b2.stairs_down(5, 25, "gurgu-b3", "forge")         # ... reached round its east side (7, 25..27)
place(b2, "brazier_tall", 12, 10)
place(b2, "brazier_tall", 50, 19)
b2.prop("sun_disc", 26, 9, 2, 2, on_wall=True)     # the cult's sun on the north reach's wall
b2.look(26, 10, "A disc of beaten bronze, sunk in the rock. Rays run out from it into the lava's cracks.",
        "Words are cut round the rim: WE KEEP THE FIRE, AND THE FIRE KEEPS US.")
b2.prop("burnt_banner", 44, 19, 1, 2, on_wall=True)
for pid, x, y in [("fire_idol", 10, 10), ("obsidian_spire", 56, 19), ("wall_torch", 33, 10), ("wall_torch", 16, 10),
                  ("lava_vent", 44, 13), ("cauldron_fire", 31, 21)]:
    place(b2, pid, x, y)                           # the AR props (moved from props_ar_dress/gurgu.py, CS-L263)
b2.npcs += [
    chest("gallery_north_west", "hi_potion", "a Hi-Potion", 18, 3),
    chest("gallery_north_east", "opal_helm", "an Opal Helm", 46, 3),
    chest("gallery_south_west", "cabin", "a Cabin", 14, 31),
    chest("gallery_south_east", "ether", "an Ether", 46, 31),
    chest("gallery_north_mid", "potion", "a Potion", 30, 3),                 # pass S1 (S1-4c): the original's size, more chests
    chest("gallery_south_mid", "phoenix_down", "a Phoenix Down", 30, 31),
    chest("gallery_bend", "soft", "a Soft", 2, 17),
    chest("gallery_giant_sword", "giant_sword", "a Giant Sword", 52, 3),   # pass CG-2: the original's Gurgu Giant Sword
]
b2.write_gurgu("Gurgu Volcano B2: the upper lava gallery, a hairpin west and back east; four lava streams, each with "
               "one stone ford, cross it.",
               {"arrival": [55, 7], "west": [6, 7], "down": [58, 24], "forge": [5, 27]}, table=UPPER, bg="fire_temple")
print("gurgu-b1, gurgu-b2 written")
