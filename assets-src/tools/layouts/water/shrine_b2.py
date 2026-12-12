"""Sea Shrine B2, the cloister (docs/WORLD_PLAN.md 4.6, stage S24; WAT-D) -> assets-src/maps/sea-shrine-b2.yaml.

  python3 -I assets-src/tools/layouts/water/shrine_b2.py && python3 -I assets-src/tools/build_map.py sea-shrine-b2

The sea folk's cloister, one floor above the nave. The stairwell from B3 comes up in the south-east stair room; a
two-wide walk runs all the way round the garth, a sunken sea garden of kale beds under the tide, so either way round
leads to the north-west stair room and its stair up to the grotto. Off the north walk, three narrow cells (two with
chests, one with the tally of the last brother who stayed); off the south walk, the chapter house with the third
chest. S1-4e (FF1's size): the infirmary east of the stair room, the ossuary below the chapter house and the
refectory off the west walk, each with a chest in a niche.

Classic pass D: a ClassicFloor (shrine_common.Floor). The brothers' cells start on row 3 (CS-L287: a wall top over
the north walk's 2-row face), so their two chests stand one row lower than on mainline (the pin fixture's `moved`);
the garth's water has its kerb, the walls their tops.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shrine_common import NOTE, Floor, chest, place, talk  # noqa: E402

W, H = 48, 40


def build() -> Floor:
    f = Floor("sea-shrine-b2", "Sea Shrine B2", W, H)
    g = f.g
    g.rect(8, 6, 27, 23, "-")            # the cloister walk ...
    g.rect(10, 8, 25, 21, "≈")           # ... round the garth, a sea garden under the tide
    g.rect(2, 5, 7, 10, "-")             # the north-west stair room (the stair up)
    g.rect(28, 19, 33, 25, "-")          # the south-east stair room (from B3)
    for x in (13, 18, 23):
        g.rect(x, 3, x, 5, "_")          # the brothers' cells off the north walk (dead ends; CS-L287: from row 3)
    g.rect(17, 24, 18, 24, "-")          # the chapter house door
    g.rect(11, 25, 24, 27, "+")          # the chapter house, kelp-dark
    for x0, x1 in ((11, 16), (19, 24)):  # CS-L287: a 3-row wall between the south walk and the chapter house (the
        g.rect(x0, 23, x1, 23, "W")      # walk one row there, the house two; its door column stays open)
        g.rect(x0, 25, x1, 25, "W")
    g.rect(2, 11, 2, 14, "_")            # the stair room's flooded closet (a dead end)
    # S1-4e: the cloister's outer rooms, at FF1's size
    g.rect(34, 21, 37, 22, "-")          # the stair room's east passage ...
    g.rect(38, 12, 45, 30, "-")          # ... to the infirmary
    g.rect(42, 10, 42, 11, "_")          # its north niche (a dead end)
    g.rect(22, 28, 23, 30, "-")          # the chapter house's south door ...
    g.rect(12, 31, 33, 36, "-")          # ... to the ossuary
    g.rect(12, 37, 12, 38, "_")          # its west niche (a dead end)
    g.rect(7, 19, 7, 20, "-")            # the west walk's door ...
    g.rect(2, 17, 6, 27, "-")            # ... to the refectory
    g.rect(2, 28, 2, 29, "_")            # its south niche (a dead end)
    g.faces(2)
    f.stairs_up(3, 3, "sea-shrine-b1", "down")               # up to the grotto
    f.stairs_down(30, 22, "sea-shrine-b3", "up")             # back down to the nave
    for x, y in ((9, 5), (27, 5), (8, 21), (27, 21)):
        f.put("coral_pillar", x, y, 1, 2)                    # the cloister's corner columns
    f.put("lectern", 14, 26)                                 # the chapter house
    f.put("copyist_desk", 21, 26)
    f.put("kelp_wall", 5, 3, 1, 2)
    f.put("sea_globe", 4, 18)                                # the refectory
    f.put("barnacle_barrel", 6, 26)
    f.put("barnacle_barrel", 5, 26)
    for x, y in ((14, 32), (20, 34), (29, 33)):
        f.put("drowned_bones", x, y)                         # the ossuary's dead
    f.put("broken_pillar", 25, 31, 1, 2)
    f.put("font", 40, 13, 2, 1)                              # the infirmary's healing font
    f.put("fallen_column", 43, 27, 2, 1)
    for pid, x, y in (("kelp", 6, 4), ("kelp", 33, 18), ("coral_pink", 27, 20), ("coral_pink", 3, 9),
                      ("barrel_tipped", 7, 9)):
        place(f, pid, x, y)                                  # the AR dressing (was props_ar_dress/sea_shrine.py)
    f.npcs += [
        chest("b2_cell_w", "phoenix_down", "a Phoenix Down", 13, 3),
        chest("b2_cell_e", "opal_armlet", "an Opal Armlet", 23, 3),
        chest("b2_chapter_power", "power_gauntlet", "a Power Gauntlet", 24, 27),
        chest("b2_infirmary_axe", "light_axe", "a Light Axe", 42, 10),               # pass CG-2 (C13): FF1's Sea Shrine B2
        chest("b2_ossuary_staff", "mage_staff", "a Mage Staff", 12, 38),   # pass CG-2 (C14)
        chest("b2_refectory", "cabin", "a Cabin", 2, 29),
        {"id": "wat_d_brother", "sprite": "mage", "tint": "#6f9aa6", "x": 13, "y": 26, "dialog": talk(
            ["A drowned brother of the shrine reads at the chapter table. The pages do not turn; the water turns them.",
             "\"The garth was our garden. The king said the sea would tend it, and it has, better than we did.\"",
             "\"Go up if you want counsel. The sea folk above are kinder than we were.\""],
            ["The brother has closed his book.", "\"The garden is drying at the edges. I had forgotten the colour "
             "of the kale in the light.\""])},
    ]
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U20, U21, U22, U23): FF1's door rooms, unlocked
    f.room("chapter_house", [(11, 25, 24, 27)], [(17, 24), (18, 24), (22, 28), (23, 28)])
    f.room("ossuary", [(12, 31, 33, 36), (12, 37, 12, 38)], [(22, 30), (23, 30)])
    f.room("infirmary", [(38, 12, 45, 30), (42, 10, 42, 11)], [(37, 21), (37, 22)])
    f.room("refectory", [(2, 17, 6, 27), (2, 28, 2, 29)], [(7, 19), (7, 20)])
    return f


def main() -> None:
    f = build()
    f.look(18, 2, "Scratched on the cell wall, a tally of days, then of years, then nothing.",
           "At the end of it: I STAYED TO KEEP THE GARDEN. THE GARDEN KEPT ME.")
    f.look(10, 8, "Under the water lies a garden: rows of sea-kale in stone beds, swaying in a current you cannot "
           "feel.")
    f.look(20, 30, "Niches line the ossuary walls, each with a shell where a name was written.",
           "The water has taken the names and left the shells.")
    print(f.write_shrine("b2", "Sea Shrine B2: the cloister round a drowned garth; the stair up to the grotto is "
                               "north-west.\n" + NOTE, {"down": [30, 21], "up": [3, 5]}))


if __name__ == "__main__":
    main()
