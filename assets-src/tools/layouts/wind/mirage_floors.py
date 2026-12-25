"""The Mirage Tower (docs/WORLD_PLAN.md 4.7, stage S27; WND-D1), original layouts -> assets-src/maps/mirage-*.yaml.

  python3 -I assets-src/tools/layouts/wind/mirage_floors.py && python3 -I assets-src/tools/build_map.py mirage-1f mirage-2f mirage-3f

  mirage-1f  the vestibule (the overworld door's `arrival`) and its chime door, a `keyItemGates` pair that wants the
             `chime` (beyond it, `inner`); then the spiral gallery: an outer ring round the shaft's foot, open both
             ways from the door to the stair-cut at its north side, and an inner ring blocked just east of where it is
             entered, so the walker winds the long way round it to the core (S1-4f: one turn shorter, the original's story);
             the bronze store off the outer ring's east side and the lamp room off the vestibule (S1-4f); the core's stair up, and the sealed well at the shaft's foot (its own stair up, a chest, and the
             landing of the fall from 2F)
  mirage-2f  two half-floors either side of the open shaft, joined only by a bronze bridge; the west half runs from the
             arrival hall up a corridor to the north room (the stair down into the well) and the ledge to the bridge;
             one cracked span off the bridge
             drops the walker into the 1F well (one-way); the east half holds the stair up and (S1-4f) the windlass
             room; the gallery of winds lies under the west half
  mirage-3f  the console room (two orrery rooms off the stairwell's bay, S1-4f): a console of bronze dials with a square socket (`requiredItem: cube`, cutscene
             `mirage_ascent`, onceFlag SKY_FORTRESS_OPEN, which warps to `sky-castle-1f` `arrival`); the bronze ring
             in the floor before it lifts the party to the sky castle again once SKY_FORTRESS_OPEN is set

Classic pass D (CS-L290..CS-L293): ClassicFloors (mirage_common.Floor). 2F's shaft is open void over the depth layers
(its lip and cliff painted by the compiler), the cracked span a drawn hole that says it will give way; 3F's console is
a bronze prop with a talk-only NPC on it, and the console and the ring each have their lit state (a patch pair on
SKY_FORTRESS_OPEN); the ring's cells warp (`effect: warp`, rule 43).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from wind.mirage_common import OPEN, WALL, Floor, chest, mrg, place  # noqa: E402

DOOR = ("A tall door of pale metal fills the arch, without handle or keyhole. Along its frame runs a row of small "
        "bronze cups, and it gives off a faint hum, as if it were waiting to hear one note.")
SHAFT = (16, 3, 23, 26)                  # 2F's open shaft (x0, y0, x1, y1; CS-L291: its south lip a wall top over the gallery's face)
SPAN = (19, 17)                          # 2F's cracked span, the drop to 1F's well
DEPTH = {"rects": [[SHAFT[0], SHAFT[1], SHAFT[2], SHAFT[3]]],
         "layers": [{"image": "mirage_far", "factor": 0.4}, {"image": "mirage_mid", "factor": 0.65}]}


def floor1() -> None:
    """1F: the vestibule, the spiral and the well."""
    f1 = Floor("mirage-1f", "Mirage Tower 1F", 52, 40, "1f")
    g = f1.g
    for x0, y0, x1, y1 in [(2, 3, 35, 4), (2, 27, 35, 28), (2, 3, 3, 28), (34, 3, 35, 28)]:
        g.carve(x0, y0, x1, y1)              # the outer ring
    for x0, y0, x1, y1 in [(7, 8, 30, 9), (7, 22, 30, 23), (7, 8, 8, 23), (29, 8, 30, 23)]:
        g.carve(x0, y0, x1, y1)              # the inner ring
    g.carve(24, 5, 25, 7)                    # outer ring -> inner ring, the stair-cut at the north side (S1-4f)
    g.rect(26, 8, 27, 9, "W")                # the inner ring is blocked just east of its way in
    g.carve(12, 13, 25, 19)                  # the core round the shaft's foot
    g.rect(15, 13, 22, 17, "W")              # the well's walls
    g.carve(16, 15, 21, 16, "%")             # the well: fallen masonry at the shaft's foot
    g.rect(12, 13, 14, 19, "W")              # CS-L290: no west arm and no pass under the well (its south wall had one
    g.rect(15, 18, 22, 19, "W")              # row) ...
    g.carve(23, 20, 25, 21)                  # ... so the inner ring climbs at its far end into the core's east arm
    g.carve(32, 16, 33, 16)                  # the outer ring's east spur (a dead end)
    g.carve(9, 16, 10, 16)                   # the inner ring's west spur (a dead end)
    g.carve(13, 32, 24, 36)                  # the vestibule
    g.carve(12, 34, 12, 34)                  # its two niches (dead ends)
    g.carve(25, 34, 25, 34)
    g.carve(18, 29, 19, 31, "+")             # the chime door's arch (its first row is the gate)
    g.carve(18, 37, 19, 39)                  # the way out to the sands
    g.carve(36, 15, 37, 16)                  # S1-4f: the outer ring's east door ...
    g.carve(38, 6, 49, 26)                   # ... to the bronze store
    g.carve(26, 32, 36, 38)                  # S1-4f: the lamp room, through the vestibule's east niche
    g.faces(2)
    f1.stairs_up(24, 11, "mirage-2f", "arrival")    # CS-L290: at the head of the east arm
    f1.stairs_up(18, 13, "mirage-2f", "well")
    f1.transitions += [{"x": x, "y": 39, "targetMap": "overworld", "targetEntrance": "wnd_mirage"} for x in (18, 19)]
    for x in (14, 23):
        f1.put("sky_statue", x, 33, 1, 2)    # the builders, arms raised to the sky
    for x in (16, 21):
        place(f1, "wall_torch", x, 30)
    for x, y in ((6, 1), (31, 1), (18, 6)):
        f1.put("banner", x, y, 1, 2)
    place(f1, "wall_torch", 23, 11)
    f1.put("orrery", 23, 15)
    f1.put("masonry_heap", 16, 16, 2, 1)     # what came down the shaft
    for x, y in ((47, 8), (48, 8), (47, 24), (48, 24)):
        f1.put("sand_crate", x, y)
    f1.put("windlass", 43, 20, 2, 1)         # the bronze store's spare windlass
    f1.put("bronze_lamp", 27, 35, 1, 2)      # the lamp room's lamps
    f1.put("bronze_lamp", 35, 35, 1, 2)
    f1.put("lectern", 31, 33)
    f1.put("sand_drift", 22, 35)
    for pid, x, y in (("obelisk", 2, 2), ("standing_torch", 35, 2), ("wall_torch", 13, 30), ("wall_torch", 24, 30),
                      ("sand_urn", 25, 18), ("sun_brazier", 25, 15), ("sand_urn", 21, 33)):
        place(f1, pid, x, y)                 # the AR dressing (was props_ar_dress/mirage.py)
    f1.npcs += [
        chest("outer_spur", "cabin", "a Cabin", 20, 3),  # CS-L290: on the ring (its spur was a thin wall)
        chest("inner_spur", "phoenix_down", "a Phoenix Down", 10, 16),
        chest("well", "diamond_helm", "a Diamond Helm", 21, 15),
        chest("store_north_helmet", "heal_helmet", "a Heal Helmet", 40, 12),        # pass CG-2 (C15): the original's Mirage 1F
        chest("store_south", "ether", "an Ether", 40, 19),
        chest("store_deep", "phoenix_down", "a Phoenix Down", 44, 15),
        chest("lamp_north", "cabin", "a Cabin", 28, 33),
        chest("lamp_south", "hi_potion", "a Hi-Potion", 28, 37),
    ]
    f1.gates += [{"x": x, "y": 31, "requiredItem": "chime", "permanent": False, "message": DOOR} for x in (18, 19)]
    f1.look(14, 34, "Words are cut into the statue's base: \"We built upward, one floor a night, until the ground let "
            "go of us.\"")
    f1.look(18, 14, "Light falls into the well from far above, down the open shaft. The fallen masonry is still warm "
            "from the sun.")
    print(f1.write_mirage("Mirage Tower 1F: the vestibule and its chime door; the spiral gallery round the shaft's "
                          "foot.", {"arrival": [18, 37], "inner": [18, 29], "up": [24, 13], "well": [18, 15],
                                    "shaft": [20, 16]},
                          # the well is reached only from 2F (its stair down, or the fall): a reach root, and no
                          # chokepoint check (1F's only static NPCs are the three chests, each at a dead end)
                          extra={"no_static_chokepoints": False}, roots=["well"]))


def floor2() -> None:
    """2F: the two half-floors and the bridge over the open shaft."""
    f2 = Floor("mirage-2f", "Mirage Tower 2F", 52, 40, "2f")
    g = f2.g
    g.carve(3, 22, 13, 27)                   # west half: the south hall (the arrival)
    g.carve(3, 8, 4, 21)                     # the west corridor
    g.carve(3, 5, 13, 9)                     # the north room
    g.carve(10, 3, 10, 4)                    # its north spur (a dead end)
    g.carve(5, 14, 6, 14)                    # the corridor's east spur (a dead end)
    g.carve(13, 10, 14, 15)                  # the ledge down the shaft's west lip
    g.carve(25, 11, 36, 17)                  # east half: the hall at the shaft's east lip
    g.carve(37, 14, 39, 14)                  # its east passage (S1-4f) ...
    g.carve(40, 9, 50, 22)                   # ... to the windlass room
    g.carve(8, 28, 9, 29)                    # S1-4f: the south hall's door ...
    g.carve(3, 30, 30, 37)                   # ... down to the gallery of winds
    g.carve(31, 8, 32, 10)                   # hall -> the north wing
    g.carve(27, 4, 36, 7)                    # the north wing
    g.carve(37, 5, 37, 5)                    # its end
    g.carve(33, 18, 34, 21)                  # hall -> the south wing
    g.carve(27, 22, 36, 27)                  # the south wing (the stair up)
    g.carve(36, 28, 36, 28)                  # its south nook
    g.faces(2)
    g.rect(*SHAFT, "x")                      # the open shaft, set after the faces (CS-L291: a void over the depth)
    g.carve(15, 14, 24, 15, "+")             # the bronze bridge over the shaft
    g.carve(SPAN[0], SPAN[1] - 1, SPAN[0], SPAN[1] - 1, "+")   # the stub of the span off the bridge
    g.set(*SPAN, "%")                        # the cracked span, where it gives way
    f2.stairs_down(5, 26, "mirage-1f", "up")
    f2.stairs_down(4, 6, "mirage-1f", "well")
    f2.stairs_up(28, 20, "mirage-3f", "arrival")
    f2.holes([SPAN], lambda x, y: ("mirage-1f", "shaft"), small=("cracked_span",),
             cue=["The bronze plate here is split by deep cracks, and sags under your weight.",
                  "Through the gaps there is nothing but the shaft, and the well far below."])
    for x, y in [(29, 12), (34, 12), (29, 16), (34, 16), (44, 15), (47, 15)]:
        f2.put("pillar", x, y, 1, 2)
    for x in (6, 12):
        f2.put("banner", x, 3, 1, 2)
    place(f2, "wall_torch", 30, 2)
    place(f2, "wall_torch", 9, 20)
    f2.put("windlass", 45, 19, 2, 1)         # the windlass that raised the floors
    f2.put("masonry_heap", 48, 12, 2, 1)
    f2.put("sky_statue", 16, 30, 1, 2)       # the gallery of winds
    f2.put("sand_drift", 24, 33)
    f2.put("fallen_column", 26, 35, 2, 1)
    f2.put("orrery", 35, 5)
    for pid, x, y in (("obelisk", 27, 3), ("standing_torch", 8, 21), ("wall_torch", 8, 3), ("sand_urn", 28, 26),
                      ("sun_brazier", 26, 15)):
        place(f2, pid, x, y)                 # the AR dressing (was props_ar_dress/mirage.py)
    f2.npcs += [
        chest("north_spur", "ether", "an Ether", 10, 3),
        chest("north_wing", "diamond_armlet", "a Diamond Armlet", 37, 5),
        chest("south_nook_hammer", "thor_hammer", "a Thor Hammer", 36, 28),
        chest("windlass_north", "hi_potion", "a Hi-Potion", 41, 11),                # S1-4f
        chest("windlass_south", "ether", "an Ether", 41, 18),
        chest("windlass_deep", "cabin", "a Cabin", 46, 10),
        chest("gallery_west", "phoenix_down", "a Phoenix Down", 5, 31),
        chest("gallery_east", "hi_potion", "a Hi-Potion", 12, 31),
    ]
    f2.look(14, 13, "The tower is hollow here: the shaft falls away past the ledge into the dark, and far below a "
            "patch of daylight lies on the well's floor.")
    print(f2.write_mirage("Mirage Tower 2F: two half-floors joined by a bronze bridge over the open shaft; a cracked "
                          "span drops to 1F.", {"arrival": [4, 26], "well": [6, 6], "up": [28, 22]},
                          extra={"depth": DEPTH}))


def floor3() -> None:
    """3F: the console room."""
    f3 = Floor("mirage-3f", "Mirage Tower 3F", 28, 30, "3f")
    g = f3.g
    g.carve(6, 5, 21, 19)                    # the round chamber
    g.carve(4, 7, 23, 17)
    g.carve(11, 5, 16, 7, "+")               # the console's dais
    g.carve(11, 20, 16, 21)                  # the stairwell's bay
    g.carve(2, 12, 3, 12)                    # the west alcove (a dead end)
    g.carve(24, 12, 25, 12)                  # the east alcove (a dead end)
    g.carve(21, 3, 21, 4)                    # the lookout slot (a dead end)
    g.carve(10, 21, 10, 22)                  # S1-4f: the bay's west door ...
    g.carve(3, 22, 9, 28)                    # ... to the west orrery room
    g.carve(17, 21, 17, 22)                  # and its east door ...
    g.carve(18, 22, 24, 28)                  # ... to the east orrery room
    g.faces(2)
    f3.stairs_down(13, 20, "mirage-2f", "up")
    # the ring (CS-L292): dark, then lit once the console wakes; every cell warps to the sky castle while it is lit
    f3.put("ring_dark", 13, 9, 2, 2, block=False)
    f3.patch("mrg_ring_lit", OPEN, [(13, 9), (14, 9), (13, 10), (14, 10)], ground="-",
             objects=[{"type": "deco", "parts": mrg("ring_lit", 2, 2), "x": 13, "y": 9, "block": False,
                       "behind_rows": 0}])
    f3.transitions += [{"x": x, "y": y, "targetMap": "sky-castle-1f", "targetEntrance": "arrival", "requiredFlag": OPEN,
                        "effect": "warp"} for y in (9, 10) for x in (13, 14)]
    # the console (CS-L292): a bronze prop with the talk-only NPC on it, its needles up once SKY_FORTRESS_OPEN is set
    f3.put("console_off", 13, 5)
    f3.patch("mrg_console_on", OPEN, [(13, 5)], terrain=WALL,
             objects=[{"type": "deco", "parts": mrg("console_on"), "x": 13, "y": 5}])
    f3.put("lectern", 14, 5)
    for x in (11, 16):
        f3.put("orrery", x, 5)
    for x, y in [(7, 8), (20, 8), (7, 15), (20, 15)]:
        f3.put("pillar", x, y, 1, 2)
    for x in (8, 19):
        place(f3, "wall_torch", x, 3)
    f3.put("bronze_lamp", 5, 22, 1, 2)       # the orrery rooms
    f3.put("orrery", 6, 26)
    f3.put("orrery", 21, 26)
    f3.put("bronze_lamp", 24, 22, 1, 2)
    for pid, x, y in (("obelisk", 6, 4), ("wall_torch", 23, 5), ("sun_brazier", 7, 18), ("sand_urn", 20, 18)):
        place(f3, pid, x, y)                 # the AR dressing (was props_ar_dress/mirage.py)
    f3.npcs += [
        chest("west_alcove", "white_robe", "a White Robe", 2, 12),
        chest("east_alcove", "defender", "a Defender", 25, 12),
        chest("orrery_west_a", "hi_potion", "a Hi-Potion", 8, 24),                  # S1-4f
        chest("orrery_west_b", "ether", "an Ether", 4, 27),
        chest("orrery_east_a", "phoenix_down", "a Phoenix Down", 19, 24),
        chest("orrery_east_b", "cabin", "a Cabin", 23, 27),
        {"id": "mirage_console", "sprite": "none", "x": 13, "y": 5, "requiredItem": "cube",
         "cutscene": {"id": "mirage_ascent", "onceFlag": OPEN},
         "dialog": [{"condition": OPEN,
                     "text": ["The dials stand still now, every one of them pointing up. The bronze ring in the floor "
                              "glows; step onto it to rise."]},
                    {"condition": "item:cube",
                     "text": ["Something in your pack grows warm and heavy as you near the console: the cube. Its "
                              "faces are cut with the same marks as the socket's rim."]},
                    {"text": ["A console of bronze dials, waist-high, every needle lying flat. In its centre is a "
                              "square socket the size of a fist, its rim worn smooth by a hand that is long gone.",
                              "The ring of bronze set into the floor before it is cold and dark."]}]},
    ]
    f3.look(21, 3, "Through a slot in the wall the desert lies far below, white in the sun.",
            "Above, where the sky should be empty, a shape hangs that the eye will not hold.")
    print(f3.write_mirage("Mirage Tower 3F: the console room; the cube wakes the console, and the ring before it lifts "
                          "you to the sky.",
                          # `ring`: the return point in front of the ring, for a way back down from the sky castle
                          {"arrival": [12, 20], "ring": [13, 11]}))


floor1()
floor2()
floor3()
