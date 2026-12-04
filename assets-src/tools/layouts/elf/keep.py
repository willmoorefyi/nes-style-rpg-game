"""The Western Keep (docs/WORLD_PLAN.md 4.2, stage S6; ELF-O), original layouts -> assets-src/maps/western-keep-*.yaml.

  python3 -I assets-src/tools/layouts/elf/keep.py && python3 -I assets-src/tools/build_map.py western-keep-1f western-keep-2f

  western-keep-1f  the courtyard between two wings; a long hall across the north joins the wings' stair rooms, so 1F
                   is one loop (courtyard, west wing, long hall, east wing); two dead-end store passages; the grand
                   stair in the courtyard's north wall climbs straight to the throne room (pass S1)
  western-keep-2f  the throne room between two galleries, each reached by its own stair from 1F; the false king on the
                   one whole throne, the second throne beside it broken and empty

KEEP (playtest 2026-12-03, "the western keep is a ruined castle where the only residents are bats and Astos
himself"): the keep is a ruin. No courtier, guard, steward or page lives here any more (the six 1F / 2F residents and
the mirror king are gone); its only people are the false king and Astos (one NPC each, on one cell: the boss set-up
below). The floors are cracked and dim, heaped with fallen masonry (`%`, the warm temple rubble), the pillars broken
and toppled, the furniture tipped over, the walls hung with cobwebs and chains; the torches are dead but by the
throne. The walkable layout, the routes, the stairs, the four chests and the two Mystic Key niches are as they were
(the travel figures of ff1-travel.yaml's `western_keep` stay in window): the rubble is walkable floor, and every
blocking piece stands off the ways, in corners and against walls.

Bats (the user's cave bat field sheet `bat`, 2026-12-03; it hovers and flaps instead of walking): four flit about the
ruin, the courtyard (20, 19) and the long hall (18, 8) on 1F, the two galleries (4, 12) and (29, 12) on 2F.

Pass S1 (S1-4a, docs/STEPS_FF1_PLAN.md 4.2): FF1's keep has no random battles (chance 0), and its story route (gate
to the king) is about 23 steps: the grand stair gives that route; the wings, galleries and chests stay for the clear.

The false king asks for the crown from the Marsh Cave (he sits his throne from the start, as in FF1; 2026-12-03, before that he appeared only once the Marsh Cave's guard had fallen).
His cutscene `elf_o_crown_taken` takes it, pays the party off with an Ether and sets ELF_O_CROWN_GIVEN; then Astos
stands in his place, and talking to him starts the fight (astos and his three gargoyle sentinels). His
postVictoryCutscene `elf_astos_unmasked` gives the crystal eye (D-W14) and points to Matoya (the herb chain, PT3-B4;
the pointer was a 1F courtier's line before KEEP).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import Room as BaseRoom  # noqa: E402

KITS = ["castle", "interior", "town", "temple"]          # temple: the broken pillars and the fallen columns
# KEEP: a ruin's materials: the flags cracked, moss in the joints, the wood floors rotten, the runners faded, the walls
# grimed, fallen masonry `%`
MATS = {"floor_stone": {"from": "ar_temple_floor", "shade": 0.78, "sat": 0.7},
        "in_wall_face": {"from": "castle_wall_in", "shade": 0.56, "sat": 0.7},
        "in_wall_top": {"from": "slate", "shade": 0.36}, "floor": {"from": "ar_wood_floor", "shade": 0.5, "sat": 0.6},
        "carpet": {"from": "carpet", "shade": 0.5, "sat": 0.55},
        "rubble": {"from": "ar_temple_rubble", "shade": 0.66, "sat": 0.6}}
TRIM = [92, 104, 84]                          # tarnished elven green-gold, gone dull
LEGEND = "legend: W wall top  F wall face  - flagstone  _ wood floor  + faded runner  % fallen masonry (walkable)"
NOTE = ("Concept: an elven border keep fallen to ruin, taken by a dark elf who sits its one whole throne in the "
        "king's shape; bats and dust are its only other tenants.\n"
        "Distinct: a long hall that loops the two wings together; twin stairs that each reach their own gallery; a "
        "throne room with a whole throne and a broken one; gargoyle sentinels on the plinths that wake with the "
        "false king.\n"
        "Topology: 1F -> 2F (twin stairs from the two wings, so 1F's loop closes through 2F too; the grand stair "
        "from the courtyard to the throne room) -> 2F boss.")
# pass S1 (S1-4a, user ruling D-S2 2026-11-28): FF1's keep has no random battles, chance 0
QUIET = {"encounterChance": 0, "encounters": [], "battleBackgrounds": {"default": "abandoned_castle"},
         "no_static_chokepoints": True, "no_unreachable_walkable": True}
EXIT = {"map": "overworld", "entrance": "elf_keep"}


class Room(BaseRoom):
    def write(self, header: str, entrances: dict, extra: dict | None = None):
        return super().write(header, entrances, kits=KITS, mats=MATS, trim=TRIM, quiet=QUIET, script="elf/keep.py",
                             legend=LEGEND, music="dungeon", extra={"exit": EXIT, **(extra or {})})


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_ELF_O_{cid.upper()}", "dialog": [f"You found {label}!"]}


def rubble(g, cells, keep=()) -> None:
    """Fallen masonry (`%`, walkable) on the floor cells of `cells`, never on `keep` (stair feet, chests)."""
    for x, y in cells:
        if (x, y) not in keep and g[x, y] in "-_+":
            g.set(x, y, "%")


def broken_pillar(room, x, y) -> None:
    """A pillar snapped at mid-height (the temple's broken column, 1x2, in the keep's pale stone)."""
    room.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], x, y, style="pale_stone", collide="alpha")


def fallen(room, x, y) -> None:
    """A toppled column lying east-west over two floor cells (blocks both)."""
    room.deco([["fallen_l", "fallen_r"]], x, y, style="pale_stone")


# ════════════════════════════ 1F: courtyard, wings, the long hall ════════════════════════════
f1 = Room("western-keep-1f", "Western Keep 1F", 36, 31)
g = f1.g
g.carve(11, 6, 24, 9, "+")               # the long hall (north), a faded runner down its length
g.carve(2, 6, 9, 11)                     # the west stair room
g.carve(26, 6, 33, 11)                   # the east stair room
g.carve(10, 7, 10, 8, "+")               # long hall <-> west stair room
g.carve(25, 7, 25, 8, "+")               # long hall <-> east stair room
g.carve(2, 14, 9, 23, "_")               # the west wing: the old guard hall
g.carve(26, 14, 33, 23)                  # the east wing: the old chapel
g.carve(5, 12, 6, 13)                    # west stair room <-> guard hall
g.carve(29, 12, 30, 13)                  # east stair room <-> chapel
g.carve(12, 14, 23, 23)                  # the courtyard
g.carve(10, 18, 11, 19)                  # courtyard <-> guard hall
g.carve(24, 18, 25, 19)                  # courtyard <-> chapel
g.carve(16, 24, 19, 28)                  # the gatehouse passage
g.carve(17, 29, 18, 30)                  # the gate, out to the moor
g.carve(3, 24, 3, 27, "_")               # the west store passage (a dead end)
g.carve(32, 24, 32, 27)                  # the east store passage (a dead end)
KEEP1 = {(4, 5), (5, 5), (30, 5), (31, 5), (15, 13), (16, 13), (15, 14), (17, 28), (3, 27), (32, 27)}
# the fallen masonry: heaps along the walls, under the broken pillars and where the runner has torn
rubble(g, [(14, 15), (15, 15), (13, 16), (21, 21), (20, 22), (21, 22), (13, 22), (14, 22), (22, 16), (22, 15),
           (12, 17), (12, 18), (23, 19), (23, 20), (16, 24), (19, 24), (19, 25), (16, 28), (19, 28),
           (11, 6), (12, 6), (24, 6), (24, 9), (23, 9), (17, 9), (18, 9),
           (2, 6), (3, 6), (2, 7), (9, 11), (8, 11), (33, 6), (33, 7), (26, 11), (27, 11),
           (2, 15), (2, 16), (9, 20), (9, 21), (4, 23), (33, 15), (33, 16), (26, 19), (26, 20), (31, 23),
           (15, 7), (16, 7), (16, 8), (20, 6), (21, 6), (21, 7), (22, 14), (12, 23), (13, 23), (33, 10), (2, 11)], KEEP1)
g.faces(2)
f1.stairs_up(4, 4, "western-keep-2f", "arrival")          # the west wing's stair
f1.stairs_up(30, 4, "western-keep-2f", "arrival_east")    # the east wing's stair
f1.stairs_up(15, 12, "western-keep-2f", "arrival_centre")  # the grand stair, straight up to the throne room
f1.transitions += [{"x": x, "y": 30, "targetMap": "overworld", "targetEntrance": "elf_keep"} for x in (17, 18)]
for x in (12, 18, 24):                   # the hall's tall windows, the panes between them long gone to cobwebs
    f1.wall([["arch_window_top"], ["arch_window_bottom"]], x, 4)
f1.pillar(12, 14)                        # of the courtyard's four pillars two still stand
f1.pillar(23, 22)
broken_pillar(f1, 23, 14)
broken_pillar(f1, 12, 22)
fallen(f1, 19, 15)                       # the king's statue is gone; a column lies across the flags before the gate
fallen(f1, 13, 20)
f1.deco([["crate"]], 2, 14)              # the guard hall: an empty rack, a lone stand, the stores broken open
f1.deco([["weapon_rack"]], 9, 14)
f1.deco([["armor_stand"]], 8, 21)
fallen(f1, 5, 19)
f1.wall([["tapestry"]], 28, 12)          # the chapel: a faded tapestry, the lectern, a toppled column
f1.deco([["lectern"]], 29, 15)
fallen(f1, 27, 21)
broken_pillar(f1, 2, 8)                  # the stair rooms' corner columns, snapped
broken_pillar(f1, 33, 8)
BAT_LINES = {                              # every NPC says its own lines (tests/data/actOneDialog.test.ts, CT-10)
    "courtyard": ["Eek! Eek!", "The bat wheels once round your head and flits up into the broken arches."],
    "hall": ["Skree!", "It hangs from a rusted chain, folds its wings, and watches you with two red pinpricks."],
    "west_gallery": ["Chit-chit-chit...", "A bat darts out of a cobweb, scattering dust over the rotten floorboards."],
    "east_gallery": ["Eeeee!", "The bat swoops low over the toppled armour racks and is gone into the dark."],
}


def bat(bid: str, x: int, y: int) -> dict:
    """One of the keep's bats: it wanders and only squeaks (FF1's Northwest Castle has bats and Astos, nobody else)."""
    return {"id": f"keep_bat_{bid}", "sprite": "bat", "x": x, "y": y, "wander": True, "dialog": BAT_LINES[bid]}


f1.npcs += [
    bat("courtyard", 20, 19),
    bat("hall", 18, 8),
    chest("courier", "phoenix_down", "a Phoenix Down", 3, 27),
    chest("chapel", "ether", "an Ether", 32, 27),
]
f1.write("Western Keep 1F: the ruined courtyard between the old guard hall and the chapel; the long hall joins the "
         "two stair rooms.\n" + NOTE,
         {"arrival": [17, 28], "up": [4, 6], "up_east": [30, 6], "up_centre": [15, 14]}, extra={"canSave": False})

# ════════════════════════════ 2F: the galleries and the throne room ════════════════════════════
f2 = Room("western-keep-2f", "Western Keep 2F", 34, 26)
g = f2.g
g.carve(2, 6, 7, 22, "_")                # the west gallery
g.carve(26, 6, 31, 22, "_")              # the east gallery
g.carve(11, 5, 22, 17)                   # the throne room
g.carve(14, 6, 19, 17, "+")              # the royal runner to the dais
g.carve(8, 14, 10, 15)                   # west gallery <-> throne room
g.carve(23, 14, 25, 15)                  # east gallery <-> throne room
g.carve(4, 3, 4, 5, "_")                 # the west gallery's reliquary niche (a dead end)
g.carve(29, 3, 29, 5, "_")               # the east gallery's armoury niche (a dead end)
g.carve(15, 18, 18, 21)                  # the antechamber below the throne room (its south end is a dead end)
KEEP2 = {(3, 20), (4, 20), (29, 20), (30, 20), (16, 11), (17, 11), (3, 19), (29, 19), (16, 13), (14, 7), (14, 8),
         (4, 3), (4, 4), (4, 5), (29, 3), (29, 4), (29, 5)}
rubble(g, [(19, 7), (20, 7), (21, 7), (21, 8), (22, 6), (22, 7), (20, 16), (21, 16), (21, 17), (19, 17),
           (11, 16), (11, 17), (12, 17), (11, 6), (11, 7), (2, 6), (2, 7), (7, 10), (7, 11), (2, 16), (2, 17),
           (6, 22), (7, 22), (26, 7), (31, 9), (31, 10), (26, 15), (26, 16), (31, 21), (31, 22), (15, 21), (18, 18)],
       KEEP2)
g.faces(2)
f2.stairs_down(3, 20, "western-keep-1f", "up")            # back to the west wing
f2.stairs_down(29, 20, "western-keep-1f", "up_east")      # back to the east wing
f2.stairs_down(16, 11, "western-keep-1f", "up_centre")    # the grand stair, down to the courtyard
f2.deco([["throne_0_0", "throne_0_1"], ["throne_1_0", "throne_1_1"]], 13, 5, fit=True)    # the false king's throne
# the second throne: cold grey stone, its velvet rotted away, a column fallen across its foot (inspect: its seat)
f2.deco([["throne_0_0", "throne_0_1"], ["throne_1_0", "throne_1_1"]], 19, 5, fit=True, style="slate")
for x in (12, 21):
    f2.wall([["arch_window_top"], ["arch_window_bottom"]], x, 3)
for x in (16, 17):
    f2.wall([["banner"]], x, 3)            # the only banners left hang behind the false king's chair
for (x, y) in [(11, 9), (22, 9), (11, 13), (22, 13)]:
    f2.deco([["fiend_statue_top"], ["fiend_statue_bottom"]], x, y)    # the gargoyle sentinels on their plinths
f2.pillar(13, 16)
broken_pillar(f2, 20, 16)
f2.deco([["gold_heap"]], 7, 6)             # Astos's hoard in the west gallery
f2.deco([["crate"]], 26, 6)                # the east gallery's stores, long since looted
fallen(f2, 3, 13)                          # the galleries' fallen columns
fallen(f2, 29, 9)
broken_pillar(f2, 7, 17)
broken_pillar(f2, 26, 17)
f2.npcs += [
    bat("west_gallery", 4, 12),
    bat("east_gallery", 29, 12),
    chest("reliquary", "gold_armlet", "a Gold Armlet", 4, 3),
    chest("armoury", "hi_potion", "a Hi-Potion", 29, 3),
    # the false king takes the crown (his cutscene `elf_o_crown_taken`, behind the crown, takes it and sets
    # ELF_O_CROWN_GIVEN, which hides him); Astos then stands in his place and talking to him starts the fight. A boss
    # NPC must not be talkable before its stage's needs hold (the verifier's no-skip proof counts a talkable boss as
    # reached), hence two NPCs on one cell; and the take is a cutscene, so the false king stays a quest event even
    # with his crown requirement removed (mutation GT-7).
    {"id": "false_king", "sprite": "king", "x": 14, "y": 7, "hideIf": "ELF_O_CROWN_GIVEN",   # on his throne from the start, as in FF1 (2026-12-03)
     "requiredItem": "crown", "cutscene": {"id": "elf_o_crown_taken", "requiredFlag": "MARSH_GUARD_DEFEATED", "onceFlag": "ELF_O_CROWN_GIVEN"},
     "dialog": [
         {"condition": "item:crown", "text": ["King: My crown! You found it in the fens. Give it here, faithful ones."]},
         {"text": ["King: You come before your king with empty hands?",
                   "My crown was lost in the Marsh Cave, in the fens to the south-west, when the marsh swallowed my escort.",
                   "Bring it to me, and the keep will remember you."]}]},
    {"id": "astos", "sprite": "king", "tint": "#9a86c4", "x": 14, "y": 7, "showIf": "ELF_O_CROWN_GIVEN",
     "hideIf": "ASTOS_DEFEATED",
     "dialog": ["The crowned figure's eyes have gone black from lid to lid.",
                "Astos: You brought my crown home. Now kneel, and let me see how loyal subjects die."]},
]
SECOND_THRONE = [{"x": 20, "y": 6, "text": [
    "A second throne, cold grey stone. Its velvet has rotted to threads and its back is split.",
    "The dust on the seat lies unbroken. No one has sat here in an age."]}]
# PT3-R2 (docs/PLAYTEST_PT3_PLAN.md R1 table L4, L5): FF1's locked room, as the two niches behind Mystic Key doors
f2.room("reliquary", [(4, 3, 4, 4)], [(4, 5)])
f2.room("armoury", [(29, 3, 29, 4)], [(29, 5)])
KEEP_DOORS = [Room.door_gate(x, 5, "An iron door shuts the niche. Its lock is of a curious make, finer than the keep's.")
              for x in (4, 29)]
f2.write("Western Keep 2F: the ruined throne room between the west and east galleries; the false king waits on the "
         "one whole throne.\n" + NOTE,
         {"arrival": [3, 19], "arrival_east": [29, 19], "arrival_centre": [16, 13], "boss": [14, 8]},
         extra={"canSave": False, "keyItemGates": KEEP_DOORS, "inspect": SECOND_THRONE,
                "scriptedEncounters": [{
                    "x": 14, "y": 7, "npc": "astos", "enemyIds": ["astos", "gargoyle", "gargoyle", "gargoyle"],
                    "flag": "ASTOS_DEFEATED", "requiredFlags": ["MARSH_GUARD_DEFEATED", "ELF_O_CROWN_GIVEN"],
                    "isBoss": True, "postVictoryCutscene": "elf_astos_unmasked",
                    "message": "His face runs like wet wax, and the stone gargoyles on the plinths stir and spread wings. "
                               "Astos: The crown, and the keep, and now your lives. A fair trade!"}]})
print("western-keep-1f, western-keep-2f written")
