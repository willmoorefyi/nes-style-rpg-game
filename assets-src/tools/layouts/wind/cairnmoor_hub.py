"""Cairnmoor B1, the moot hall (docs/CLASSIC_SITES_PLAN.md 7.1 site 22, cs22; band B6) ->
assets-src/maps/wnd-cairnmoor-b1.yaml.

  python3 -I assets-src/tools/layouts/wind/cairnmoor_hub.py && python3 -I assets-src/tools/build_map.py wnd-cairnmoor-b1

Design sheet ~/temp/ff-game/cs7/design/site_22.md 4. Four barrow mouths on Gaia's moors (`wnd_cairn_1` .. `_4`) each
come down a stair into their own barrow chamber, and the four chambers open by short passages on one hall, the moot
hall. In the east and west chambers stands a ward stone with its lever (`CS22_WARD_E`, `CS22_WARD_W`, once): waking
one lights its ward lamp by the capstone in the hall. The capstone over the stair down lifts only when both wards are
awake (its look's `requiredFlags`, either order), setting `CS22_CAPSTONE`; the stair under it leads to B2.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import CAIRN_1, OUT, chest, cs7, deco_at, pair, table_lines  # noqa: E402
from cs_wnd_common import floor  # noqa: E402

N = 22
WARD_E, WARD_W, CAP = "CS22_WARD_E", "CS22_WARD_W", "CS22_CAPSTONE"
CAPSTONE = (25, 20)                       # the capstone's top-left (2x2), over the stair down
CELLS = [(25, 20), (26, 20), (25, 21), (26, 21)]
NOTE = ("Concept: the barrows of the moor's old kings, four mounds on the heather above one great hall where the "
        "dead held their moot; the deepest barrow holds the last thane.\n"
        "Distinct: peat-dark earth walls held by roots, laid flagstones, standing stones and peat cairns, burial "
        "niches, ward stones that wake with a green light, a capstone over the stair down.\n"
        "Topology: four mouths (N, E, S, W) -> four barrow chambers -> the moot hall; the east and west chambers' "
        "wards (both, either order) -> the capstone -> B2 -> B3 the thane's barrow.\n")
W, H = 52, 40
MOUTHS = {  # entrance: (stair x, stair y, overworld entrance)
    "from_n": (25, 2, "wnd_cairn_1"), "from_e": (44, 13, "wnd_cairn_2"),
    "from_s": (28, 29, "wnd_cairn_3"), "from_w": (7, 13, "wnd_cairn_4")}


def ward(f, flag: str, side: str, lever: tuple[int, int], sigil: tuple[int, int]) -> None:
    """A ward stone's lever (once) and the sigil stone beside it (the hint, L5)."""
    pair(f, flag, "ward_lever", "ward_lever_on", *lever)
    f.look(lever[0], lever[1] + 1, {"condition": flag, "text": [f"The {side} ward is awake. Its stone glows green."]},
           {"text": [f"The {side} ward stone, a lever of black oak set in it.", "Throw the lever?"]},
           setFlag=flag, once=True,
           onText=[f"The lever drops. A green light runs into the {side} ward stone,",
                   "and far off, in the moot hall, a lamp answers it."])
    f.deco(cs7("ward_sigil", 1, 2), *sigil)
    f.look(sigil[0], sigil[1] + 1, "A sigil stone: two wards carved as eyes, east and west, over a lifted capstone.",
           "Under it: \"BOTH WARDS WAKE, AND THE STONE IS LIFTED. ONE ALONE SLEEPS.\"")


def build():
    f = floor(N, "wnd-cairnmoor-b1", "Cairnmoor, the moot hall", W, H, "wind/cairnmoor_hub.py", "cairnmoor",
              (OUT, "wnd_cairn_1"))
    g = f.g
    for r in ((18, 15, 33, 26),                                # the moot hall
              (22, 4, 29, 9), (25, 10, 26, 14),                # the north barrow and its passage
              (39, 15, 47, 24), (34, 20, 38, 21),              # the east barrow (the east ward)
              (22, 31, 31, 36), (25, 27, 26, 30),              # the south barrow
              (4, 15, 12, 24), (13, 20, 17, 21)):              # the west barrow (the west ward)
        g.carve(*r, "-")
    g.carve(21, 18, 30, 23, "_")                               # the laid flags round the capstone
    g.faces(2)
    for ent, (x, y, out) in MOUTHS.items():
        f.stairs_up(x, y, OUT, out)
    f.look(24, 3, "Daylight falls down the north barrow's stair. The heather of the moor is up there.")
    ward(f, WARD_E, "east", (46, 20), (46, 16))
    ward(f, WARD_W, "west", (5, 20), (5, 16))
    pair(f, WARD_W, "ward_lamp", "ward_lamp_lit", 22, 17)       # the hall's two ward lamps, one per ward (L4)
    pair(f, WARD_E, "ward_lamp", "ward_lamp_lit", 29, 17)
    # the capstone: lifted on both wards; the stair under it (a gate and the transition need CS22_CAPSTONE)
    f.deco(cs7("capstone_shut", 2, 2), *CAPSTONE, block=False)
    f.patch("cs22_capstone_open", CAP, CELLS, ground="_", objects=[deco_at("capstone_open", *CAPSTONE, 2, 2, block=False)])
    cap_msg = [{"condition": CAP, "text": ["The capstone lies aside. Steps go down into the dark."]},
               {"text": ["A great capstone, flat on the floor. Two eyes are carved in it, both closed."]}]
    # the look's own cell (25, 21) keeps only its open line (empty while shut), so a
    # bump there says nothing and a press reaches the look, not a gate's line first
    f.gates += [{"x": x, "y": y, "requiredFlag": CAP, "permanent": False,
                 "message": cap_msg[:1] if (x, y) == (25, 21) else cap_msg} for x, y in CELLS]
    f.transitions += [{"x": x, "y": 20, "targetMap": "wnd-cairnmoor-b2", "targetEntrance": "arrival", "requiredFlag": CAP}
                      for x in (25, 26)]
    f.look(25, 21, {"condition": CAP, "text": ["The capstone lies aside. Steps go down into the dark."]},
           {"text": ["A great capstone with two carved eyes, east and west.", "Lift it?"]},
           setFlag=CAP, once=True, requiredFlags=[WARD_E, WARD_W],
           blockedText=["You heave, but the stone will not stir. The lamps beside it are dark;",
                        "the sigil says both wards must wake."],
           onText=["Both carved eyes open with a green light, and the capstone grinds aside.",
                   "A stair goes down into the barrow under the hall."])
    # dressing
    for x, y in ((19, 15), (32, 15), (19, 25), (32, 25)):
        f.deco(cs7("standing_stone", 1, 2), x, y)
    for x in (21, 30):
        f.deco(cs7("root_curtain", 1, 2), x, 13, on_wall=True)
    for x, y in ((23, 2), (28, 2), (40, 13), (10, 13), (30, 29)):
        f.deco(cs7("burial_niche", 1, 2), x, y, on_wall=True)
    for x, y in ((29, 7), (43, 23), (12, 15), (31, 35), (18, 21)):
        f.deco(cs7("peat_cairn"), x, y)
    f.deco(cs7("grave_slab", 1, 2), 41, 18)
    f.deco(cs7("grave_slab", 1, 2), 8, 21)
    f.deco(cs7("urn_heap"), 23, 34)
    f.deco(cs7("bone_heap"), 45, 23)
    f.deco(cs7("grave_goods", 2, 1), 10, 23)
    f.look(26, 6, "A barrow chamber, its roof held up by roots as thick as a man.",
           "A passage leads south to a hall where four such barrows meet.")
    chests = [chest(N, "north", 22, 8, band="B6"), chest(N, "east", 47, 24, band="B6"),
              chest(N, "south", 22, 36, band="B6"), chest(N, "west", 4, 24, band="B6")]
    return f, chests


def main() -> None:
    f, chests = build()
    f.npcs += chests
    print(table_lines(chests))
    ents = {"from_n": [25, 5], "from_e": [44, 16], "from_s": [28, 32], "from_w": [7, 16], "from_b2": [25, 24]}
    print(f.write_floor("Cairnmoor B1: the four barrows and the moot hall.\n" + NOTE, ents, table=CAIRN_1,
                        backdrop="evil_temple"))


if __name__ == "__main__":
    main()
