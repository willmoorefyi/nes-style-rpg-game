"""The Tusk Barrens' ice caves B1, B2 and the calving ground (docs/CLASSIC_SITES_PLAN.md 7.1 site 27, cs27; band B7)
-> assets-src/maps/wnd-tusk-cave-b1.yaml, -cave-b2.yaml, wnd-tusk-calving.yaml.

  python3 -I assets-src/tools/layouts/wind/tusk_caves.py && python3 -I assets-src/tools/build_map.py wnd-tusk-cave-b1

Design sheet ~/temp/ff-game/cs7/design/site_27.md 5. B1, the drop: the party falls through the thin ice onto the snow
heap under the lake -> the ice hall (two chests; the druid's floor) -> the crevasse in its north-west corner, where an
old trapper's rope lies coiled: thrown up (`CS27_ROPE`, once) it hangs down from the surface, the way back up to the
lake shore (a gate and the transition read it). B2, the ice galleries (three chests; the shaman's floor) -> the ice
ladder down. The calving ground: the glacier's foot under the lake, where the Tusk King keeps his herd's young, with
two sabertooths (the boss chest).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import ICE_CAVE, OUT, chest, cs7, deco_at, floor, table_lines  # noqa: E402
from sites.site_span import pit, span  # noqa: E402

N = 27
EXIT = (OUT, "wnd_barrens")
ROPE = "CS27_ROPE"
SCRIPT = "wind/tusk_caves.py"
CREVASSE = (10, 17)                          # the crevasse (1x2) on the ice hall's floor, its foot the way up
NOTE = ("Concept: the caves under the Barrens' frozen lake, where the meltwater runs to the glacier's foot and the "
        "mammoths' king keeps the calving ground.\n"
        "Distinct: blue glacier ice and snow flags, ice columns, a snow heap under a hole in the roof, a crevasse and "
        "an old trapper's rope, mammoth bones, an ice ladder, a throne of tusks.\n"
        "Topology: the thin ice -> B1 the drop and the ice hall (the rope, the way back up) -> B2 the ice galleries -> "
        "the ice ladder -> the calving ground -> the Tusk King.\n")


def b1():
    f = floor(N, "wnd-tusk-cave-b1", "The Tusk Barrens, the ice caves", 48, 38, SCRIPT, "frost", EXIT)
    g = f.g
    for r in ((18, 4, 29, 11), (23, 12, 24, 16),             # the drop under the thin ice
              (6, 17, 41, 30), (36, 31, 37, 33), (30, 34, 43, 35)):   # the ice hall, the way down
        g.carve(*r, "-")
    g.carve(12, 20, 35, 27, "_")
    g.faces(2)
    f.deco(cs7("bone_heap"), 20, 5)
    f.look(23, 6, "You landed on a heap of snow under a hole in the ice. Far above, the lake's ice shows grey.",
           "There is no climbing back up that way.")
    # the crevasse: an old rope lies by it; thrown up, it is the way back to the shore
    x, y = CREVASSE
    f.deco(cs7("crevasse", 1, 2), x, y, walk_cells=[[0, 1]], behind_rows=0)
    f.patch("cs27_rope_top", ROPE, [(x, y)], terrain=1,
            objects=[deco_at("crevasse_rope", x, y, 1, 2, walk_cells=[[0, 1]], behind_rows=0)])
    f.patch("cs27_rope_foot", ROPE, [(x, y + 1)],
            objects=[deco_at("crevasse_rope", x, y, 1, 2, walk_cells=[[0, 1]], behind_rows=0)])
    f.deco(cs7("rope_coil"), x + 1, y + 2)
    f.patch("cs27_rope_coil", ROPE, [(x + 1, y + 2)], ground=f.g[x + 1, y + 2])   # thrown, the coil is gone (L4)
    msg = [{"condition": ROPE, "text": ["The rope hangs down the crevasse. You can climb it to the lake shore."]},
           {"text": ["A crevasse runs up through the ice toward daylight, too sheer and slick to climb bare-handed."]}]
    f.gates.append({"x": x, "y": y + 1, "requiredFlag": ROPE, "permanent": False, "message": msg})
    f.transitions.append({"x": x, "y": y + 1, "targetMap": "wnd-tusk-barrens", "targetEntrance": "from_cave",
                          "requiredFlag": ROPE})
    # the throw is the coil's look (beside the crevasse, not on its gated foot: a bump there shows the gate's line)
    f.look(x + 1, y + 2, {"condition": ROPE, "text": ["The rope is thrown; it hangs down the crevasse from the shore above."]},
           {"text": ["An old trapper's rope coiled by the crevasse, a grapnel on its end.",
                     "Throw it up the crevasse?"]}, setFlag=ROPE, once=True,
           onText=["The grapnel flies up the crevasse and catches. The rope hangs taut: a way back up."])
    for cx, cy in ((8, 21), (39, 21), (8, 28), (39, 28)):
        f.deco(cs7("ice_column", 1, 2), cx, cy)
    f.deco(cs7("mammoth_skull", 2, 1), 22, 29)
    f.stairs_down(40, 34, "wnd-tusk-cave-b2", "arrival")
    chests = [chest(N, "hall_west", 6, 30), chest(N, "hall_east", 41, 17), chest(N, "drop", 29, 4)]
    ents = {"from_ice": [24, 8], "from_b2": [38, 34], "cs27_anchor_druid": [30, 24]}
    return f, ents, chests, ["from_b2"]


def b2():
    f = floor(N, "wnd-tusk-cave-b2", "The Tusk Barrens, the ice galleries", 44, 34, SCRIPT, "frost", EXIT)
    g = f.g
    for r in ((4, 4, 15, 10), (9, 11, 10, 13), (4, 14, 39, 22),   # the ladder foot, the galleries
              (32, 23, 33, 25), (24, 26, 39, 31)):             # the meltwater cave
        g.carve(*r, "-")
    g.carve(8, 16, 35, 20, "_")
    g.carve(27, 28, 33, 30, "≈")
    g.faces(2)
    f.stairs_up(6, 2, "wnd-tusk-cave-b1", "from_b2")
    for cx in (12, 20, 28):
        f.deco(cs7("ice_column", 1, 2), cx, 15)
    f.deco(cs7("frozen_mammoth", 2, 2), 16, 19)
    f.look(16, 20, "A young mammoth frozen in the gallery's ice, curled as if asleep.",
           "Fresh tracks, far bigger, lead past it and down the ice ladder.")
    f.deco(cs7("bone_heap"), 37, 30)
    f.deco(cs7("ice_ladder", 1, 2), 36, 24, on_wall=True)
    f.stairs_down(25, 29, "wnd-tusk-calving", "arrival")
    chests = [chest(N, "gallery_west", 4, 22), chest(N, "gallery_east", 39, 14), chest(N, "meltwater", 24, 31)]
    return f, {"arrival": [8, 5], "from_calving": [27, 27], "cs27_anchor_shaman": [33, 18]}, chests, None


def calving():
    f = floor(N, "wnd-tusk-calving", "The Tusk Barrens, the calving ground", 40, 30, SCRIPT, "frost", EXIT)
    g = f.g
    for r in ((13, 23, 26, 28), (6, 4, 33, 16)):   # the ladder foot, the ground
        g.carve(*r, "-")
    g.carve(10, 6, 29, 14, "_")
    stair = {(x, y) for x in range(22, 26) for y in range(20, 24)}
    pit(f, 18, 17, 22, 7, 6, seed=2703, keep=stair)          # the meltwater crack before the ground (CS-L163)
    g.faces(2)
    boss = span(f, "tusk_bridge", 18, 17, 22, "south")
    f.stairs_up(23, 21, "wnd-tusk-cave-b2", "from_calving")
    f.deco(cs7("tusk_throne", 2, 2), 19, 5)
    f.look(19, 6, "A throne of mammoth tusks bound with hide, the herd king's seat at the glacier's foot.")
    for cx, cy in ((8, 6), (31, 6), (8, 13), (31, 13)):
        f.deco(cs7("ice_column", 1, 2), cx, cy)
    f.deco(cs7("mammoth_skull", 2, 1), 12, 15)
    f.look(17, 22, "Mammoth tusks, lashed with hide, bridge a crack of black meltwater in the ice.",
           "The herd's own dead, laid down for the living to cross. They creak under any weight.")
    f.boss(*boss, ["tusk_king", "sabertooth", "sabertooth"],
           "The tusk bridge shudders. The herd's king steps onto its far end, tusks lowered, his cats beside him: "
           "the Tusk King!")
    chests = [chest(N, "ladder_foot", 26, 28), chest(N, "ground_west", 6, 15, last=True),
              chest(N, "throne", 22, 6, boss=True)]
    return f, {"arrival": [23, 23]}, chests, None


def main() -> None:
    for build, head in ((b1, "The Tusk Barrens B1: the drop and the ice hall.\n"),
                        (b2, "The Tusk Barrens B2: the ice galleries.\n"),
                        (calving, "The Tusk Barrens: the calving ground.\n")):
        f, ents, chests, roots = build()
        f.npcs += chests
        print(table_lines(chests))
        print(f.write_floor(head + NOTE, ents, table=ICE_CAVE, roots=roots, backdrop="ice_cave"))


if __name__ == "__main__":
    main()
