"""The Tusk Barrens, the tundra (docs/CLASSIC_SITES_PLAN.md 7.1 site 27, cs27; band B7) ->
assets-src/maps/wnd-tusk-barrens.yaml.

  python3 -I assets-src/tools/layouts/wind/tusk_barrens.py && python3 -I assets-src/tools/build_map.py wnd-tusk-barrens

Design sheet ~/temp/ff-game/cs7/design/site_27.md 4. The tusk gate from the snowfield -> the tundra, where the
mammoth herd grazes (M10: each herd beast stands on one of its grazing cells, picked anew at each entry, never on a
way in; the solver blocks them all) -> the trappers' camp (two chests, the beastmaster's tent) -> the frozen lake: its
ice holds, but for the dark ice by the frozen pool (M9, `CS27_THIN_*`): the first step makes it crack, the second drops
the party into the ice caves below (B1). The crevasse mouth by the lake's shore is where the rope from B1 comes up
(`from_cave`). The lake's island (a chest) and the old mammoth's grave (a chest).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import BARRENS, OUT, chest, crack, cs7, extra, floor, pair, table_lines  # noqa: E402

N = 27
EXIT = (OUT, "wnd_barrens")
W, H = 64, 50
ROPE = "CS27_ROPE"                                         # the rope thrown up from B1 (tusk_caves.py)
THIN = [(44, 26), (45, 26), (46, 26), (44, 27), (45, 27), (46, 27)]   # the dark ice by the frozen pool
NOTE = ("Concept: the tundra east of Lufenia where the mammoths still graze, its frozen lake roofing the ice caves "
        "where their king keeps his calving ground.\n"
        "Distinct: snowfield and lake ice, open leads of black water, hide tents and drying racks of the trappers, "
        "mammoth skulls and a mammoth frozen in the ice, a crevasse with a rope, a herd that is never where it was.\n"
        "Topology: the tusk gate -> the tundra (the herd) -> the camp | the frozen lake -> the thin ice -> B1 the ice "
        "caves (the rope) -> B2 -> the calving ground -> the Tusk King.\n")
HERD = [  # (id, its grazing cells; the first is where it stands in the source)
    ("cs27_mammoth_a", [(12, 14), (18, 11), (9, 22), (15, 19)]),
    ("cs27_mammoth_b", [(22, 16), (27, 12), (20, 24), (25, 21)]),
    ("cs27_mammoth_c", [(12, 30), (17, 34), (8, 36), (21, 31)]),
    ("cs27_mammoth_d", [(28, 30), (30, 26), (26, 35), (34, 33)]),
]


HERD_LINES = {  # each beast its own lines (no two NPCs say the same thing)
    "cs27_mammoth_a": ["The old bull swings its tusks and goes on grazing. It is as big as a house.",
                       "Tomorrow it will be somewhere else on the snow; the herd never stands in one place."],
    "cs27_mammoth_b": ["A cow mammoth scrapes the snow from the moss with one tusk and does not look up.",
                       "Next time you come it will have moved on to fresher moss."],
    "cs27_mammoth_c": ["A young mammoth snorts frost at you and stamps, then loses interest.",
                       "It follows the others wherever the wind leaves the moss bare."],
    "cs27_mammoth_d": ["This mammoth's tusks are scarred by old spears. It watches you and chews.",
                       "The herd wanders the barrens; it will not be standing here again."],
}


def herd() -> list[dict]:
    return [{"id": hid, "sprite": "mammoth", "x": cells[0][0], "y": cells[0][1],
             "dialog": [{"text": HERD_LINES[hid]}],
             "placements": [list(c) for c in cells]} for hid, cells in HERD]


def build():
    f = floor(N, "wnd-tusk-barrens", "The Tusk Barrens", W, H, "wind/tusk_barrens.py", "barrens", EXIT)
    g = f.g
    for r in ((31, 40, 32, H - 1), (5, 8, 58, 39)):            # the way in, the tundra
        g.carve(*r, "-")
    g.carve(36, 10, 55, 30, "_")                               # the frozen lake
    for r in ((40, 13, 43, 15), (49, 18, 52, 21), (38, 22, 40, 24)):   # open leads of black water
        g.carve(*r, "≈")
    g.carve(47, 12, 54, 16, "≈")
    g.carve(49, 13, 52, 15, "-")                               # the lake's island
    g.carve(53, 14, 54, 14, "_")                               # ... and the ice bar out to it
    g.carve(48, 26, 50, 28, "≈")                               # the frozen pool's open eye
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": EXIT[0], "targetEntrance": EXIT[1]} for x in (31, 32)]
    f.look(30, 44, "The tusk gate opens on the snowfield to the south.")
    crack(f, "cs27_thin_ice", THIN, ("wnd-tusk-cave-b1", "from_ice"), "CS27_THIN")
    f.deco(cs7("mammoth_skull", 2, 1), 41, 30)
    f.look(42, 30, "A mammoth skull set up on the shore as a trappers' sign. Its tusks point at the dark ice.",
           "Scratched on it: \"THIN ICE. IT CRACKS ONCE AND WARNS YOU. IT DOES NOT WARN TWICE.\"")
    f.npcs += herd()
    f.deco(cs7("hide_tent", 2, 2), 8, 9)
    f.deco(cs7("hide_tent", 2, 2), 14, 9)
    f.look(9, 10, "A trappers' tent of mammoth hide, its flap tied shut. The camp is empty but for its gear.")
    f.deco(cs7("rope_coil"), 11, 10)
    f.deco(cs7("bone_heap"), 17, 10)
    f.deco(cs7("frozen_mammoth", 2, 2), 37, 17)
    f.look(37, 18, "A mammoth frozen in the lake ice, its eyes open. It has been there longer than Lufenia.")
    pair(f, ROPE, "crevasse", "crevasse_rope", 56, 6, on_wall=True)
    f.look(56, 7, "A crevasse in the cliff by the lake, a rope hanging down it into the dark.",
           "The trappers climb up from the ice caves this way, when they have a rope down there.")
    for x, y in ((6, 38), (57, 38), (24, 8)):
        f.deco(cs7("ice_column", 1, 2), x, y)
    for x, y in ((34, 9), (5, 26)):
        f.deco(cs7("mammoth_skull", 2, 1), x, y)
    f.deco(cs7("barrens_gate", 2, 2), 31, 38, walk_cells=[[0, 1], [1, 1]], behind_rows=0)
    chests = [chest(N, "camp_west", 5, 8), chest(N, "camp_east", 18, 8), chest(N, "island", 52, 13),
              chest(N, "grave", 58, 39)]
    return f, chests


def main() -> None:
    f, chests = build()
    f.npcs += chests
    print(table_lines(chests))
    ents = {"arrival": [31, 42], "from_cave": [56, 8], "cs27_anchor_beastmaster": [12, 12]}
    print(f.write_floor("The Tusk Barrens: the tundra, the herd and the frozen lake.\n" + NOTE, ents, table=BARRENS,
                        backdrop="ice_cave", extra=extra(f)))


if __name__ == "__main__":
    main()
