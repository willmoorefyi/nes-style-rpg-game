"""The Western Keep 2F plan (written by layouts/elf/keep.py): the throne room between its galleries, Astos's single-file
aisle, the reliquary and the armoury (classic pass tranche A, CS-L220..CS-L239)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from keep_common import Floor, Room, bat, chest, place, rubble  # noqa: E402


def floor_2f() -> Floor:
    f = Floor("western-keep-2f", "Western Keep 2F", 34, 26)
    g = f.g
    g.carve(2, 6, 7, 22, "+")                # the west gallery, its floorboards rotten
    g.carve(26, 6, 31, 22, "+")              # the east gallery
    g.carve(11, 5, 22, 17)                   # the throne room
    g.carve(8, 14, 10, 15)                   # west gallery <-> throne room
    g.carve(23, 14, 25, 15)                  # east gallery <-> throne room
    g.carve(4, 3, 4, 5, "+")                 # the west gallery's reliquary niche (a dead end)
    g.carve(29, 3, 29, 5, "+")               # the east gallery's armoury niche (a dead end)
    g.carve(15, 18, 18, 21)                  # the antechamber below the throne room (its south end is a dead end)
    keep = {(3, 19), (4, 19), (29, 19), (30, 19), (16, 13), (17, 13), (4, 6), (14, 7), (14, 8), (14, 9),
            (4, 3), (4, 4), (4, 5), (29, 3), (29, 4), (29, 5)}
    rubble(g, [(19, 7), (20, 7), (21, 7), (21, 8), (22, 6), (22, 7), (20, 16), (21, 16), (21, 17), (19, 17),
               (11, 16), (11, 17), (12, 17), (11, 6), (11, 7), (2, 6), (2, 7), (7, 10), (7, 11), (2, 16), (2, 15),
               (6, 22), (7, 22), (26, 7), (31, 9), (31, 10), (26, 15), (26, 16), (31, 21), (31, 22), (15, 21), (18, 18),
               (13, 9), (15, 9), (14, 10)],
           keep)
    g.faces(2)
    f.keep(keep)
    # the stairs down, cut into the floor north of each arrival (rule 39: entered from the south)
    f.stairs_down(3, 17, "western-keep-1f", "up")            # back to the west wing
    f.stairs_down(29, 17, "western-keep-1f", "up_east")      # back to the east wing
    f.stairs_down(16, 11, "western-keep-1f", "up_centre")    # the grand stair, down to the courtyard
    f.deco([["throne_0_0", "throne_0_1"], ["throne_1_0", "throne_1_1"]], 13, 5, fit=True)    # the false king's throne
    f.prop("throne_broken", 19, 5, 2, 2)    # the second throne, cold grey stone, its back split
    f.look(20, 6, "A second throne, cold grey stone. Its velvet has rotted to threads and its back is split.",
           "The dust on the seat lies unbroken. No one has sat here in an age.")
    f.look(13, 6, "The one whole throne of the keep, its green velvet still bright. Someone keeps it dusted.",
           "Fresh scratches score the arms, as if long nails had dug into the wood.")
    # rule 37: the throne room's roof came down either side of the dais; one aisle (x 14) leads up to the throne
    f.prop("masonry_wide", 12, 7, 2, 1)
    f.prop("masonry_wide", 15, 7, 2, 1)
    f.prop("masonry_heap", 13, 8)
    f.prop("masonry_heap", 15, 8)
    for x in (12, 13, 15, 16):
        f.look(x, 7, "The roof of the throne room lies here in broken blocks, a carved beam snapped across them.")
    f.look(14, 9, "The roof has fallen in round the dais. One narrow aisle through the rubble leads up to the throne.")
    for x in (12, 21):
        f.deco([["arch_window_top"], ["arch_window_bottom"]], x, 3, on_wall=True)
    for x in (16, 17):
        f.prop("banner_torn", x, 3, 1, 2, on_wall=True)   # the only banners left hang behind the false king's chair
    for (x, y) in [(11, 9), (22, 9), (11, 13), (22, 13)]:
        f.gargoyle(x, y)                     # the gargoyle sentinels on their plinths
    f.deco([["pillar_top"], ["pillar_bottom"]], 13, 16, fit=True)
    f.broken_pillar(20, 16)
    f.prop("hoard", 6, 6, 2, 1)              # Astos's hoard in the west gallery
    f.prop("weapon_rack", 26, 4, 1, 2, on_wall=True)   # the east gallery's armoury racks, long since looted
    f.prop("armour_toppled", 30, 7, 2, 1)
    f.fallen(3, 13)                          # the galleries' fallen columns
    f.fallen(29, 9)
    f.broken_pillar(7, 17)
    f.broken_pillar(26, 17)
    f.prop("brazier_dead", 2, 20, 1, 2)
    f.prop("brazier_dead", 31, 19, 1, 2)
    f.npcs += [
        bat("west_gallery", 4, 12),
        bat("east_gallery", 29, 12),
        chest("reliquary", "gold_armlet", "a Gold Armlet", 4, 3),
        chest("armoury", "hi_potion", "a Hi-Potion", 29, 3),
        # the false king takes the crown (his cutscene `elf_o_crown_taken`, behind the crown, takes it and sets
        # ELF_O_CROWN_GIVEN, which hides him); Astos then stands in his place and talking to him starts the fight. A
        # boss NPC must not be talkable before its stage's needs hold (the verifier's no-skip proof counts a talkable
        # boss as reached), hence two NPCs on one cell; and the take is a cutscene, so the false king stays a quest
        # event even with his crown requirement removed (mutation GT-7).
        # classic playtest fix (CS-L340): the cutscene's `fight` starts the Astos battle as soon as it ends (no second
        # talk); the astos NPC below stays for the verifier's no-skip proof and a "Return to field" after a defeat
        {"id": "false_king", "sprite": "false_king", "x": 14, "y": 7, "hideIf": "ELF_O_CROWN_GIVEN",   # on his throne from the start, as in the original (2026-12-03)
         "requiredItem": "crown", "cutscene": {"id": "elf_o_crown_taken", "requiredFlag": "MARSH_GUARD_DEFEATED",
                                               "onceFlag": "ELF_O_CROWN_GIVEN", "fight": "astos"},
         "dialog": [
             {"condition": "item:crown", "text": ["King: My crown! You found it in the fens. Give it here, faithful ones."]},
             {"text": ["King: You come before your king with empty hands?",
                       "My crown was lost in the Marsh Cave, in the fens to the south-west, when the marsh swallowed my escort.",
                       "Bring it to me, and the keep will remember you."]}]},
        {"id": "astos", "sprite": "false_king", "x": 14, "y": 7, "showIf": "ELF_O_CROWN_GIVEN",
         "hideIf": "ASTOS_DEFEATED",
         "dialog": ["The crowned figure's eyes have gone black from lid to lid.",
                    "Astos: You brought my crown home. Now kneel, and let me see how loyal subjects die."]},
    ]
    for pid, x, y in (("standing_torch", 22, 4), ("wall_torch", 11, 3), ("cobweb", 9, 12), ("wall_chains", 24, 12),
                      ("cobweb", 6, 4), ("cobweb", 27, 5), ("cobweb", 31, 4), ("cobweb", 2, 5), ("cobweb", 22, 3),
                      ("cage_floor", 6, 21), ("barrel_tipped", 27, 21), ("skeleton_slumped", 15, 21),
                      ("bone_pile", 2, 11), ("skull", 31, 14), ("bone_pile", 18, 20)):
        place(f, pid, x, y)
    f.look(6, 21, "A cage on the floor, its bars bent outward from inside.")
    f.look(27, 21, "A barrel on its side, its staves sprung. Whatever was in it has long since run out.")
    # PT3-R2 (docs/PLAYTEST_PT3_PLAN.md R1 table L4, L5): the original's locked room, as the two niches behind Mystic Key doors
    f.room("reliquary", [(4, 3, 4, 4)], [(4, 5)])
    f.room("armoury", [(29, 3, 29, 4)], [(29, 5)])
    f.gates += [Room.door_gate(x, 5, "An iron door shuts the niche. Its lock is of a curious make, finer than the keep's.")
                for x in (4, 29)]
    return f


ASTOS = {"x": 14, "y": 7, "npc": "astos", "enemyIds": ["astos", "gargoyle", "gargoyle", "gargoyle"],
         "flag": "ASTOS_DEFEATED", "requiredFlags": ["MARSH_GUARD_DEFEATED", "ELF_O_CROWN_GIVEN"],
         "isBoss": True, "postVictoryCutscene": "elf_astos_unmasked",
         "message": "His face runs like wet wax, and the stone gargoyles on the plinths stir and spread wings. "
                    "Astos: The crown, and the keep, and now your lives. A fair trade!"}
