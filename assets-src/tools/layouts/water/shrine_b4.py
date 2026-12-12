"""Sea Shrine B4, the flooded halls (docs/WORLD_PLAN.md 4.6, stage S24; WAT-D) -> assets-src/maps/sea-shrine-b4.yaml.

  python3 -I assets-src/tools/layouts/water/shrine_b4.py && python3 -I assets-src/tools/build_map.py sea-shrine-b4

Two routes from the stair room (north-east, the stair up to the nave) to the throne below, each to its own stairwell.
East and round, the flooded halls: down a passage to the channel hall (a plank bridge over the channel), the long
pool hall, the tide hall, down the sluice to the deep gallery, east and up the rising passage to the lantern room and
the stairwell `down`. West, the sunken library: a corridor to the stacks, rows of shelves standing in the tide with a
sinkhole among them, south down the copyists' stair to the reading room, and on down four winding aisles to the
stairwell `down_west`. The routes meet only in the stair room. Ten chests: five in the halls, five in the library
(S1-4e: the halls and the aisles grown to FF1's size).
The whole floor is the boss approach (`canSave: false`).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shrine_common import NOTE, Floor, chest, place, talk  # noqa: E402

W, H = 64, 60


def halls(f: Floor) -> None:
    g = f.g
    g.rect(40, 10, 41, 13, "-")          # the passage south from the stair room
    g.rect(33, 14, 43, 20, "-")          # the channel hall ...
    g.rect(33, 17, 43, 17, "≈")          # ... cut by the channel ...
    g.rect(37, 17, 38, 17, "_")          # ... and its plank bridge
    g.rect(44, 15, 44, 15, "-")          # the channel hall's east alcove (a dead end)
    g.rect(38, 21, 39, 24, "-")          # the passage south to the pool hall
    g.rect(24, 25, 43, 31, "-")          # the long pool hall
    for x0 in (29, 34, 39):
        g.rect(x0, 27, x0 + 2, 29, "≈")  # its three pools
    g.rect(33, 32, 33, 33, "_")          # the pool hall's south drain (a dead end)
    # S1-4e: the halls run on at FF1's size: down to the tide hall, the sluice, the deep gallery, the rising passage
    g.rect(41, 32, 42, 37, "-")          # the passage south from the pool hall
    g.rect(24, 38, 44, 43, "-")          # the tide hall ...
    for x0 in (29, 37):
        g.rect(x0, 40, x0 + 2, 41, "≈")  # ... and its two pools
    g.rect(45, 42, 46, 42, "_")          # the tide hall's east bay (a dead end)
    g.rect(24, 44, 26, 50, "-")          # the sluice down from its west end
    g.rect(24, 51, 60, 56, "-")          # the deep gallery ...
    for x0 in (34, 46):
        g.rect(x0, 53, x0 + 2, 54, "≈")  # ... and its two cisterns
    g.rect(40, 57, 40, 58, "_")          # the deep gallery's south niche (a dead end)
    g.rect(57, 22, 60, 50, "-")          # the rising passage north from its east end
    g.rect(48, 14, 60, 21, "-")          # the lantern room (the halls' stairwell)
    g.rect(56, 12, 56, 13, "_")          # its north niche (a dead end)


def library(f: Floor) -> None:
    g = f.g
    g.rect(26, 6, 35, 7, "-")            # the corridor west from the stair room
    g.rect(4, 4, 25, 17, "+")            # the sunken library, kelp-dark
    g.rect(14, 9, 17, 11, "≈")           # the sinkhole among the stacks
    g.rect(2, 10, 3, 10, "_")            # a copyist's carrel (a dead end)
    g.rect(20, 3, 20, 3, "-")            # the map closet (a dead end; CS-L287: from row 3)
    g.rect(6, 18, 7, 26, "-")            # the copyists' stair passage south
    g.rect(3, 27, 12, 32, "-")           # the reading room
    # S1-4e: the library runs on at FF1's size: the copyists' aisles wind down through the stacks to its stairwell
    g.rect(4, 33, 5, 38, "-")            # the passage south from the reading room
    g.rect(2, 39, 18, 41, "-")           # the first aisle (east) ...
    g.rect(16, 42, 18, 44, "-")
    g.rect(2, 45, 18, 47, "-")           # ... the second (west) ...
    g.rect(2, 48, 4, 50, "-")
    g.rect(2, 51, 18, 53, "-")           # ... the third (east) ...
    g.rect(16, 54, 18, 56, "-")
    g.rect(3, 57, 18, 58, "-")           # ... and the last (west), to the stairwell
    g.rect(19, 40, 20, 40, "_")          # the first aisle's carrel (a dead end)
    g.rect(19, 52, 20, 52, "_")          # the third aisle's carrel (a dead end)
    g.rect(19, 46, 20, 46, "_")          # the second aisle's carrel (a dead end; pass CG-2: the Light Axe)
    g.rect(13, 28, 14, 28, "_")          # the reading room's east nook (a dead end; pass CG-2: the Ribbon)


def build() -> Floor:
    f = Floor("sea-shrine-b4", "Sea Shrine B4", W, H)
    f.g.rect(36, 4, 43, 9, "-")          # the stair room (from the nave)
    halls(f)
    library(f)
    f.g.faces(2)
    f.stairs_up(39, 2, "sea-shrine-b3", "down")              # back up to the nave
    f.stairs_down(50, 16, "sea-shrine-b5", "arrival")        # the halls' stairwell, to the throne's south door
    f.stairs_down(3, 57, "sea-shrine-b5", "arrival_west")    # the library's stairwell, to the throne's west door
    for y in (6, 13):                    # the stacks: rows of shelves standing in the tide (CS-L288: each one speaks)
        for x in (6, 8, 10, 19, 21, 23):
            f.put("drowned_shelf", x, y, 1, 2)
    f.put("lectern", 12, 15)
    f.put("sea_globe", 24, 4)
    f.put("copyist_desk", 4, 28)
    f.put("map_table", 9, 27, 2, 1)
    for x, y in ((34, 14), (42, 18), (24, 25), (43, 25)):
        f.put("broken_pillar", x, y, 1, 2)
    f.put("fallen_column", 35, 19, 2, 1)
    f.put("drowned_bones", 42, 30)
    for x in (28, 35):
        f.put("kelp_wall", x, 23, 1, 2)
    f.put("shell_brazier", 49, 14)                           # the lantern room's lanterns
    f.put("shell_brazier", 59, 14)
    f.put("copyist_desk", 17, 39)                            # the copyists' aisles
    for pid, x, y in (("kelp", 36, 3), ("kelp", 3, 26), ("coral_pink", 38, 19), ("coral_pink", 11, 31),
                      ("barrel_tipped", 42, 5)):
        place(f, pid, x, y)                                  # the AR dressing (was props_ar_dress/sea_shrine.py)
    f.npcs += [
        chest("b4_alcove", "coral_sword", "a Coral Sword", 44, 15),
        chest("b4_drain", "ether", "an Ether", 33, 33),
        chest("b4_carrel", "diamond_armlet", "a Diamond Armlet", 2, 10),
        chest("b4_closet", "phoenix_down", "a Phoenix Down", 20, 3),
        chest("b4_tide", "hi_potion", "a Hi-Potion", 46, 42),                        # S1-4e
        chest("b4_deep", "cabin", "a Cabin", 40, 58),
        chest("b4_lantern", "ether", "an Ether", 56, 12),
        chest("b4_aisle_one", "phoenix_down", "a Phoenix Down", 20, 40),
        chest("b4_aisle_three", "hi_potion", "a Hi-Potion", 20, 52),
        chest("b4_stacks", "soft", "a Soft", 18, 58),
        chest("b4_nook_ribbon", "ribbon", "a Ribbon", 14, 28),      # pass CG-2 (C11): FF1's Sea Shrine B4 Ribbon
        chest("b4_carrel_axe", "light_axe", "a Light Axe", 20, 46),   # pass CG-2 (C12): FF1's Sea Shrine B4 Light Axe
        {"id": "wat_d_librarian", "sprite": "old_man", "tint": "#8fb0b8", "x": 11, "y": 29, "dialog": talk(
            ["A drowned librarian sits at the map table, his finger on a chart of a city that is not there any more.",
             "\"The sky folk sent a tablet of their tongue down to us, long ago, so the sea could speak with the "
             "air. We were to copy it. We never finished.\"",
             "\"The king carried it down to his throne. A scholar on the land could finish what we began, if the "
             "tablet ever saw the sun.\""],
            ["The librarian has let go of the chart.",
             "\"Find a scholar who loves dead tongues. The sky folk's words were never meant to stay under water.\""])},
    ]
    return f


def main() -> None:
    f = build()
    f.look(15, 9, "The floor among the stacks has given way. Books float in the sinkhole, their ink running out of "
           "them in slow blue threads.")
    print(f.write_shrine("b4", "Sea Shrine B4: the flooded halls; two routes from the stair room, each to its own "
                               "stairwell down.\n" + NOTE,
                         {"arrival": [39, 4], "down": [50, 15], "down_west": [5, 57]}, extra={"canSave": False}))


if __name__ == "__main__":
    main()
