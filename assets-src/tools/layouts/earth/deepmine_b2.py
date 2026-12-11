"""The Duergar Deepmine B2, the Galleries and the Gap (docs/CLASSIC_SITES_PLAN.md 7.1 site 9, cs09; band B4) ->
assets-src/maps/ert-deepmine-b2.yaml.

  python3 -I assets-src/tools/layouts/earth/deepmine_b2.py && python3 -I assets-src/tools/build_map.py ert-deepmine-b2

The incline lands at the west galleries' foot, beside the ladderway up to B1's yard (one way). The Gap, a great chasm,
winds through the middle of the level from the west galleries to the east galleries; only the two trestle lines cross
it, one each way, on deckless trestles that wind with it through six bends, round rock fins, side by side. Far below,
seen between the sleepers, lie the old deep workings (the map's depth layers, CS-L150: scaffolds, winches, ledges with
carts, lamps still burning), drifting slower than the rock as the cart rolls. Behind the west galleries' second fall
(CS09_BLAST_STOPE) lies the old stope; east of the Gap the foreman's hut, the east stope and the stair down to the golem
works (design sheet ~/temp/ff-game/cs3/design/site_09.md 3; playtest fix 2 2026-12-10, CS-L150: the level and the
Gap enlarged and made to wind, the rides scenery, no gate or chest changed).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import DEEP_B2, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from deepmine_common import N, board, cavein, line  # noqa: E402

NOTE = ("Concept: the galleries of the No. 2 level, split by the Gap, a chasm over the old deep workings the dwarves "
        "bridged with two winding trestles; the old stope was blasted shut when the Delver came through.\n"
        "Distinct: the incline's foot and the ladderway up; the Gap, winding wall to wall through six bends round rock "
        "fins, crossed by deckless trestles one way each, the deep works lit far below; a drilled fall before the old "
        "stope; the foreman's hut and his letter.\n"
        "Topology: the incline's foot -> the west galleries (the fall: the old stope) -> the trestle east (a ride) -> "
        "the east galleries, the hut, the east stope, the stair down to B3; the return trestle west; the ladderway up "
        "to B1.")
W, H = 70, 46


def path(*corners: tuple[int, int]) -> list[tuple[int, int]]:
    """Every cell of the polyline through `corners` (each leg along a row or a column)."""
    out = [corners[0]]
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
        dx, dy = (bx > ax) - (bx < ax), (by > ay) - (by < ay)
        x, y = ax, ay
        while (x, y) != (bx, by):
            x, y = x + dx, y + dy
            out.append((x, y))
    return out


# the Gap (CS-L150): one channel per leg of the lines, void to the depths; rock fins stand between the bends
GAP = [(22, 7, 30, 14), (24, 7, 30, 32), (24, 26, 40, 32), (34, 6, 40, 32), (34, 6, 54, 12), (48, 6, 54, 30)
]
# the out line east, the return line west beside it (two cells to its left), concentric through every bend
OUT_LINE = path((17, 12), (26, 12), (26, 30), (38, 30), (38, 10), (50, 10), (50, 28), (57, 28))
BACK_LINE = path((58, 26), (52, 26), (52, 8), (36, 8), (36, 28), (28, 28), (28, 10), (19, 10))


def gap_cells() -> set[tuple[int, int]]:
    """The channels, their rims made ragged and rounded (seeded, so the same every run): every rim cell may fall back
    to rock or a rock cell beside it fall away, then two majority passes smooth the rim into a natural chasm. The cells
    within one of a line always stay void; `build` never lets the Gap eat a floor or a back wall."""
    import random
    gap = {(x, y) for x0, y0, x1, y1 in GAP for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    rails = set(OUT_LINE) | set(BACK_LINE)
    keep = {(x + dx, y + dy) for x, y in rails for dx in (-1, 0, 1) for dy in (-1, 0, 1)} & gap
    rng = random.Random(1210)
    n4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for _ in range(2):
        rim = sorted(c for c in gap if any((c[0] + dx, c[1] + dy) not in gap for dx, dy in n4))
        out = sorted({(c[0] + dx, c[1] + dy) for c in rim for dx, dy in n4} - gap)
        gap -= {c for c in rim if c not in keep and rng.random() < 0.45}
        gap |= {c for c in out if 2 <= c[0] < W - 2 and 3 <= c[1] < H - 3 and rng.random() < 0.45}
    for _ in range(3):
        nxt = set(keep)
        for y in range(3, H - 3):
            for x in range(2, W - 2):
                n = sum((x + dx, y + dy) in gap for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)
                if n >= 5 or ((x, y) in gap and n >= 4):
                    nxt.add((x, y))
        gap = nxt
    return gap


def build() -> SiteFloor:
    f = SiteFloor(N, "ert-deepmine-b2", "The Deepmine B2", W, H, script="earth/deepmine_b2.py", place="mine",
                  exit_to=("overworld", "ert_deepmine"))
    g = f.g
    for r in ((4, 4, 21, 12),                                  # the west galleries
              (9, 13, 10, 15), (4, 16, 16, 21),                # the neck and the old stope
              (55, 14, 66, 32),                                # the east galleries, on the Gap's east rim
              (60, 33, 61, 35), (56, 36, 66, 41)):             # the east stope
        g.carve(*r, "-")
    g.carve(4, 7, 13, 8, "_")                                  # the haulage track worn across the west galleries
    g.carve(57, 18, 66, 19, "_")                               # the east galleries' cart road
    for x, y in ((5, 11), (16, 19), (65, 31), (57, 40)):
        g.set(x, y, "%")
    g.faces(2)
    gap = gap_cells()
    for x, y in sorted(gap):                                   # the Gap: void to the depths (after the faces: no
        if g[x, y] == "W":                                     # back wall is drawn over it; its rim is the compiler's)
            g.set(x, y, "x")
    f.wall(cs3("incline_mouth", 2, 2), 5, 2)
    f.look(7, 4, "The incline comes down out of the dark here. Its rails end in a buffer of old timber.",
           "Nothing would ride a cart back up that slope.")
    f.wall(cs3("ladder_to_trapdoor", 1, 2), 10, 2)
    f.transitions.append({"x": 10, "y": 4, "targetMap": "ert-deepmine-b1", "targetEntrance": "ladderway"})
    g.set(10, 4, "+")                                          # the ladder's foot, worn (drawn cells: the way up)
    g.set(11, 4, "+")
    f.look(11, 4, "The ladderway: an iron ladder up to a trapdoor in the cart yard.", "It lifts when you push.")
    conv = [line(f, "trestle_east", OUT_LINE, rail_only=gap & set(OUT_LINE), open_trestle=True),
            line(f, "trestle_west", BACK_LINE, rail_only=gap & set(BACK_LINE), back=True, open_trestle=True)]
    board(f, 16, 11, "TRESTLE: EAST GALLERIES.", "Painted under it: KEEP YOUR HANDS IN THE CART.")
    board(f, 59, 24, "TRESTLE: WEST GALLERIES AND THE LADDERWAY.", "Someone has scratched a tally of crossings.")
    f.look(22, 9, "The Gap. It winds away through the level, too deep for a lamp to find the bottom.",
           "Far below, lamps still burn in the old deep workings: scaffolds, winches, carts on the ledges.")
    f.look(55, 20, "The Gap's east rim. The trestles wind out of the dark on their own sleepers.",
           "A long way down, a winch wheel turns in a draught.")
    cavein(f, "STOPE", 9, 13)
    board(f, 12, 11, "A painted board: FALL. THE OLD STOPE.", "Chalked under it: \"Blasted shut the night the Delver came through.\"")
    place(f, "bone_pile", 6, 18)
    f.look(14, 17, "The old stope, worked out and shored with timber.", "Picks lie where they were dropped.")
    f.look(58, 14, "The foreman's hut: a cot, a kettle and a letter never sent.", "\"The Delver will not stop.\"")
    place(f, "barrels", 64, 14)
    f.stairs_down(63, 29, "ert-deepmine-b3", "arrival")
    place(f, "crystal_cluster", 61, 39)
    f.wall(cs3("gold_vein", 2, 2), 15, 2)                      # gold in the faces the lines run under (CS-L113)
    f.wall(cs3("gold_vein", 2, 2), 60, 12)
    f.look(16, 4, "A vein of gold in the face, worked half out.", "The miners took what the carts could carry.")
    f.deco(cs3("crystal_spire", 1, 2), 14, 10)
    f.deco(cs3("crystal_great", 2, 2), 64, 22)
    f.npcs += [chest(N, "old_stope_west", 5, 17), chest(N, "old_stope_east", 15, 21), chest(N, "foreman", 59, 15),
               chest(N, "east_stope", 66, 37)]
    f.extra_conveyors = conv
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"incline_foot": [6, 5], "from_b3": [62, 29], "r_stope": [9, 15]}
    xs, ys = [r[0] for r in GAP] + [r[2] for r in GAP], [r[1] for r in GAP] + [r[3] for r in GAP]
    depth = {"rects": [[min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2]],
             "layers": [{"image": "deepmine_far", "factor": 0.4}, {"image": "deepmine_mid", "factor": 0.65}]}
    print(f.write_floor("The Deepmine B2: the galleries and the Gap.\n" + NOTE, ents, table=DEEP_B2,
                        roots=["from_b3", "r_stope"], backdrop="cave",
                        extra={"conveyors": f.extra_conveyors, "depth": depth}))


if __name__ == "__main__":
    main()
