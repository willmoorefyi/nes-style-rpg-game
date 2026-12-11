"""The Basilisk Mire, the fen (docs/CLASSIC_SITES_PLAN.md 7.1 site 11, cs11; band B4) -> assets-src/maps/ert-basilisk-mire.yaml.

  python3 -I assets-src/tools/layouts/earth/mire.py && python3 -I assets-src/tools/build_map.py ert-basilisk-mire

The reed gap on the cape's lake (the world door `ert_mire`, past the S12 giant) opens on a silted fen. The fen-folk's
causeways are its only ways on, and each is watched by a warden statue whose eyes open and shut: lane 1 east along the
north water, lane 2 north up the hummock causeway, lane 3 west to the half-sunk temple's island and its stair. Wait in
a hummock's lee while the eyes are open; go while they are shut (design sheet ~/temp/ff-game/cs3/design/site_11.md 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import FEN, OUT, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from mire_common import N, hummock, lane  # noqa: E402

NOTE = ("Concept: a silted lake on Sarda's wet cape, where the fen-folk set basilisk wardens along their causeways to "
        "guard the road to their temple; the folk are gone, the wardens still watch.\n"
        "Distinct: three gaze lanes, each a causeway through black fen water watched by a blinking warden, with reed "
        "hummocks for cover; the boundary stone's warning; a drowned salt cart; the fowler's hut; a heron's island.\n"
        "Topology: the reed gap -> the meadow (the warm shallows) -> lane 1 east -> the east bank (the fowler's hut) -> "
        "lane 2 north -> the north bank -> lane 3 west -> the temple island and its stair down; the heron's island off "
        "lane 3.")
W, H = 60, 46
# the causeways; each lane runs on past both ends of its causeway onto the banks, in line with its warden's eyes
# (playtest fix 2026-12-09, CS-L117): lane 1's warden on the east bank looks west along row 37, lane 2's at the north
# bank's edge looks south down column 47, lane 3's on the temple island looks east along row 5
LANE1 = [(x, 37) for x in range(15, 41)]
LANE2 = [(47, y) for y in range(8, 31)]
LANE3 = [(x, 5) for x in range(14, 36)]
GAZE1 = [(x, 37) for x in range(12, 44)]
GAZE2 = [(47, y) for y in range(5, 33)]
GAZE3 = [(x, 5) for x in range(12, 39)]
WARDEN1, WARDEN2, WARDEN3 = (44, 37), (47, 3), (11, 5)


def build() -> tuple[SiteFloor, dict]:
    f = SiteFloor(N, "ert-basilisk-mire", "The Basilisk Mire", W, H, script="earth/mire.py", place="fen",
                  exit_to=(OUT, "ert_mire"))
    g = f.g
    for r in ((15, 33, 40, 41), (42, 8, 55, 30), (14, 3, 35, 9), (10, 41, 13, 43)):   # the fen's black water
        g.rect(*r, "≈")
    for r in ((3, 34, 14, 44), (6, H - 1, 7, H - 1),          # the meadow and the reed gap
              (41, 31, 53, 43),                                # the east bank
              (36, 3, 56, 7),                                  # the north bank
              (5, 3, 13, 9)):                                  # the temple island
        g.carve(*r, "-")
    g.rect(10, 41, 13, 43, "≈")                                # the warm shallows (the meadow's south pool)
    for c in LANE1 + LANE2 + LANE3:
        g.set(*c, "_")
    blinks: list[dict] = []
    hazards: list[dict] = []
    covers = []
    for x in (18, 23, 28, 33, 38):                             # lane 1's hummocks, on its north side
        covers += [(x, 36), (x, 35), (x, 34)]
    for y in (27, 22, 17, 12):                                 # lane 2's, on its west
        covers += [(46, y), (45, y - 1), (45, y)]
    for x in (32, 22, 17):                                     # lane 3's, on its south
        covers += [(x, 6), (x, 7), (x, 8)]
    covers += [(27, 6), (28, 6), (28, 7), (27, 7)] + [(x, y) for x in (26, 27, 28) for y in (8, 9)]   # the heron's island
    for c in covers:
        g.set(*c, "_")
    g.set(27, 7, "=")                                          # the side plank to the heron's island
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "ert_mire"} for x in (6, 7)]
    lane(f, 1, GAZE1, WARDEN1, phase=0, blinks=blinks, hazards=hazards, face="w")
    lane(f, 2, GAZE2, WARDEN2, phase=1500, blinks=blinks, hazards=hazards)
    lane(f, 3, GAZE3, WARDEN3, phase=3000, blinks=blinks, hazards=hazards, face="e")
    for x in (18, 23, 28, 33, 38):
        hummock(f, x, 34)
    for y in (27, 22, 17, 12):
        hummock(f, 45, y - 1, stone=y in (22, 12))
    for x in (32, 22, 17):
        hummock(f, x, 7, stone=x == 22)
    hummock(f, 28, 6)
    f.deco(cs3("boundary_stone", 1, 2), 12, 35, behind_rows=0)
    f.look(12, 36, "BASILISK MIRE. A fen-folk boundary stone: an open eye, and under it a closed eye,",
           "and a small figure crouched behind a tussock.")
    f.deco(cs3("drowned_cart", 2, 2), 4, 38, behind_rows=0)
    # CS-L170 (rule 39): the art is a door in the temple roof (row 4) with its steps in front of it (row 5), so the
    # stair is entered from the south, on its steps; the door row blocks (it was the other way round: walked into
    # from the north over the door's lintel).
    f.deco(cs3("temple_stair_down", 2, 2), 7, 4, walkable_rows=[1])
    f.transitions += [{"x": x, "y": 5, "targetMap": "ert-basilisk-temple", "targetEntrance": "arrival"} for x in (7, 8)]
    f.look(9, 5, "Steps go down into the temple's half-sunk roof. Water laps at the third step.",
           "Over the door, carved: THE GUARDIANS SEE ONLY THE ROAD.")
    f.deco(cs3("petrified_heron"), 26, 8, behind_rows=0)
    f.look(50, 40, "The fowler's hut, its door off. A last note on the table:", "\"Never look back on the causeway.\"")
    place(f, "mushrooms_glow", 52, 32)
    place(f, "bone_pile", 44, 42)
    place(f, "mushrooms_glow", 37, 4)
    f.look(6, 43, "A reed gap in the fen's edge, trodden by fen-folk long ago.", "The cape's lake glints beyond it.")
    f.npcs += [chest(N, "drowned_cart", 6, 40), chest(N, "fowlers_hut", 52, 42), chest(N, "herons_island", 28, 9)]
    return f, {"blinks": blinks, "hazards": hazards}


def main() -> None:
    f, extra = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [6, H - 2], "temple_top": [7, 6], "cs11_anchor_beastmaster_shallows": [9, 42]}
    print(f.write_floor("The Basilisk Mire: the fen, its gaze lanes and the temple island.\n" + NOTE, ents,
                        table=FEN, roots=["temple_top"], backdrop="swamp", extra=extra))


if __name__ == "__main__":
    main()
