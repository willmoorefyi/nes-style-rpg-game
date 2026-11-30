"""Gurgu Volcano B3 to B5 (docs/WORLD_PLAN.md 4.4, stage S15; FIR-D1), original layouts -> assets-src/maps/gurgu-b3.yaml,
gurgu-b4.yaml, gurgu-b5.yaml.

  python3 -I assets-src/tools/layouts/fire/gurgu_lower.py && python3 -I assets-src/tools/build_map.py gurgu-b3 gurgu-b4 gurgu-b5

  gurgu-b3  the lower lava gallery, running north to south under B2's: three reaches that snake east, west and east
            again, each with its lava; blind cuts off them hold chests; in the west, walled off from the gallery, the
            cult's forge (hearth, racks, an anvil altar), reached only by B2's west stair: a dead end with treasure
  gurgu-b4  the basalt maze: from the north-west landing a field of open lava, broken by basalt pillars, runs
            straight to the south-east stair (the short way, every step a burn); the dry way is a corridor round the
            north and down the east side that doubles back once (at most 1.5x the short way, WORLD 4.0.2)
  gurgu-b5  the queen's ash court (`canSave: false`): the stair arrives in the north, a gallery runs east and back
            west along the court's north wall and drops into its north-west corner; an ash runner leads due south
            between four lava pools to the Ashen Queen before the crystal's altar; her fall (`fir_ashen_falls`)
            relights the fire crystal (FIRE_CRYSTAL_LIT); three alcoves and two gallery notches hold chests

Pass S1 (S1-4c): FF1's size and chance (8/256), as gurgu_upper.py; the queen and her altar stay where they were.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gurgu_common import LOWER, WON, Room, chest  # noqa: E402

SCRIPT = "fire/gurgu_lower.py"

# ════════════════════════════ B3: the lower lava gallery and the forge ════════════════════════════
b3 = Room("gurgu-b3", "Gurgu Volcano B3", 42, 46)
g = b3.g
g.carve(19, 4, 24, 8)                            # the north landing (from B2's east stair)
g.carve(12, 9, 34, 15)                           # the first reach, east to its neck ...
g.rect(12, 10, 15, 14, "%")                      # ... its west end lava
g.carve(31, 16, 33, 18)
g.carve(10, 19, 34, 26)                          # the second reach, back west ...
g.rect(24, 20, 29, 25, "%")                      # ... a lava pool in its middle, dry along both walls
g.carve(10, 27, 12, 29)
g.carve(10, 30, 34, 37)                          # the third reach, east again ...
g.rect(15, 31, 20, 36, "%")                      # ... its own lava pool
g.carve(31, 38, 32, 43)                          # the stair down to B4
g.carve(29, 3, 29, 8)                            # a dry cut north of the first reach (blind)
g.carve(35, 11, 39, 11)                          # the first reach's east cut (blind)
g.carve(35, 22, 39, 22)                          # the east cut off the second reach (blind)
g.carve(22, 27, 22, 28)                          # a south notch off the second reach (blind)
g.carve(5, 33, 9, 33)                            # the west cut off the third reach (blind)
g.carve(35, 34, 39, 34)                          # its east cut (blind)
g.carve(11, 38, 11, 43)                          # a drop off its south-west corner (blind)
g.carve(13, 4, 13, 8)                            # a cut north of the first reach's lava (blind)
g.carve(2, 12, 7, 21)                            # the forge, walled off from the gallery
g.carve(2, 22, 2, 25)                            # the forge's quench pit passage (blind)
g.faces(2)
b3.stairs_up(21, 2, "gurgu-b2", "down")
b3.stairs_up(3, 10, "gurgu-b2", "forge")
b3.stairs_down(31, 42, "gurgu-b4", "arrival")
b3.deco([["fireplace_0_0", "fireplace_0_1"], ["fireplace_1_0", "fireplace_1_1"]], 5, 10, on_wall=True)
b3.wall([["weapon_rack"]], 2, 11)
b3.deco([["armor_stand"]], 7, 13)
b3.deco([["altar_l", "altar_r"]], 4, 17)         # the anvil
b3.deco([["brazier"]], 17, 9)
b3.deco([["brazier"]], 12, 30)
b3.npcs += [
    chest("forge_anvil", "sun_blade", "a Sun Blade", 6, 20),
    chest("forge_pit", "opal_armlet", "an Opal Armlet", 2, 25),
    chest("gallery_east", "hi_potion", "a Hi-Potion", 39, 22),
    chest("gallery_west", "phoenix_down", "a Phoenix Down", 5, 33),
    chest("gallery_north_cut", "potion", "a Potion", 29, 3),                # pass S1 (S1-4c): FF1's size, more chests
    chest("gallery_first_east", "soft", "a Soft", 39, 11),
    chest("gallery_notch", "antidote", "an Antidote", 22, 28),
    chest("gallery_third_east", "ether", "an Ether", 39, 34),
    chest("gallery_drop", "tent", "a Tent", 11, 43),
    chest("gallery_lava_cut", "hi_potion", "a Hi-Potion", 13, 4),
]
b3.write("Gurgu Volcano B3: the lower lava gallery, north to south in three reaches; the sealed forge lies west of it.",
         {"arrival": [21, 5], "down": [31, 41], "forge": [3, 13]}, table=LOWER, bg="magma_temple", script=SCRIPT,
         # the forge is reached only by B2's west stair: a reach root, and no chokepoint check (it floods from the
         # arrival alone; fir_d1_sites.test.ts walks both parts round the static NPCs instead)
         extra={"no_unreachable_walkable": {"reach_roots": ["forge"]}, "no_static_chokepoints": False})

# ════════════════════════════ B4: the basalt maze ════════════════════════════
b4 = Room("gurgu-b4", "Gurgu Volcano B4", 52, 44)
g = b4.g
g.carve(2, 4, 8, 9)                              # the north-west landing (from B3)
g.carve(2, 10, 2, 14)                            # the landing's blind alcove
g.carve(9, 6, 48, 7)                             # the dry way: the north corridor ...
g.carve(47, 8, 48, 15)                           # ... down the east side ...
g.carve(41, 15, 48, 16)                          # ... doubling back west ...
g.carve(41, 17, 42, 23)
g.carve(41, 23, 48, 24)                          # ... and east again ...
g.carve(47, 25, 48, 33)                          # ... down to the stair hall
g.carve(26, 2, 26, 5)                            # a blind cut north of the corridor
g.carve(16, 2, 16, 5)                            # another, further west
g.carve(37, 2, 37, 5)                            # and one further east
g.carve(31, 2, 31, 5)                            # and one between them (pass CG-2: the Flame Shield)
g.carve(44, 17, 44, 20)                          # a blind cut in the doubling
g.carve(49, 11, 50, 11)                          # a blind notch off the east side
g.carve(38, 34, 48, 40)                          # the stair hall
g.carve(49, 37, 50, 37)                          # its blind notch
g.carve(10, 10, 34, 36, "%")                     # the lava field (the short way)
for x, y in [(13, 13), (20, 11), (27, 15), (15, 20), (22, 19), (30, 22), (12, 27), (26, 26), (19, 30), (24, 33),
             (31, 31)]:
    g.rect(x, y, x + 1, y + 1, "W")              # basalt pillars
g.rect(25, 10, 31, 17, "W")                      # two basalt shelves standing in the field (pass S1-4c: the
g.rect(12, 28, 20, 35, "W")                      # field's open lava trimmed, the short way unchanged)
g.carve(7, 10, 9, 11)                            # the stone ramp from the landing onto the field
g.carve(35, 35, 37, 36)                          # the stone lip from the field into the stair hall
g.faces(2)
b4.stairs_up(3, 2, "gurgu-b3", "down")
b4.stairs_down(43, 39, "gurgu-b5", "arrival")
b4.deco([["brazier"]], 39, 34)
b4.npcs += [
    chest("maze_north", "ether", "an Ether", 26, 2),
    chest("maze_doubling", "cabin", "a Cabin", 44, 20),
    chest("maze_alcove", "hi_potion", "a Hi-Potion", 2, 14),
    chest("lava_field", "opal_helm", "an Opal Helm", 22, 24),
    chest("maze_north_west", "potion", "a Potion", 16, 2),                  # pass S1 (S1-4c): FF1's size, more chests
    chest("maze_east_notch", "soft", "a Soft", 50, 11),
    chest("maze_hall_notch", "phoenix_down", "a Phoenix Down", 50, 37),
    chest("lava_field_south", "hi_potion", "a Hi-Potion", 11, 35),
    chest("maze_north_east", "antidote", "an Antidote", 37, 2),
    chest("lava_field_east", "ether", "an Ether", 34, 11),
    chest("maze_flame_shield", "flame_shield", "a Flame Shield", 31, 2),     # pass CG-2 (C5): FF1's Gurgu B4 Flame Shield
]
b4.write("Gurgu Volcano B4: the basalt maze; the short way wades the lava field, the dry way winds round it.",
         {"arrival": [3, 5], "down": [43, 38]}, table=LOWER, bg="magma_temple", script=SCRIPT)

# ════════════════════════════ B5: the queen's ash court ════════════════════════════
b5 = Room("gurgu-b5", "Gurgu Volcano B5", 34, 32)
g = b5.g
g.carve(11, 3, 24, 4)                            # the stair landing (from B4) and the east gallery ...
g.carve(23, 5, 24, 7)
g.carve(3, 8, 24, 9)                             # ... back west along the court's north wall ...
g.carve(4, 10, 5, 11)                            # ... and down into its north-west corner
g.carve(4, 12, 25, 27)                           # the ash court
g.carve(14, 12, 15, 21, "+")                     # the ash runner, due south to the queen
for x0, y0, x1, y1 in [(5, 14, 8, 18), (21, 14, 24, 18), (5, 22, 7, 26), (22, 22, 24, 26)]:
    g.rect(x0, y0, x1, y1, "%")                  # four lava pools
g.carve(1, 25, 3, 25)                            # the west alcove (blind)
g.carve(26, 25, 28, 25)                          # the east alcove (blind)
g.carve(26, 13, 28, 13)                          # a north-east alcove (blind)
g.carve(1, 13, 3, 13)                            # a north-west alcove (blind; pass CG-2: the Flame Armor)
g.carve(25, 3, 26, 3)                            # a notch at the east gallery's end (blind)
g.faces(2)
b5.stairs_up(13, 1, "gurgu-b4", "down")
b5.deco([["altar_l", "altar_r"]], 14, 25)        # the fire crystal's altar
for x in (11, 18):
    b5.deco([["brazier"]], x, 24)
for x in (9, 20):
    b5.pillar(x, 12)
b5.npcs += [
    chest("court_west", "opal_armor", "Opal Armor", 1, 25),
    chest("court_east", "hi_potion", "a Hi-Potion", 28, 25),
    chest("court_north_east", "ether", "an Ether", 28, 13),                 # pass S1 (S1-4c): FF1's size, more chests
    chest("court_gallery_notch", "potion", "a Potion", 26, 3),
    chest("court_gallery_west", "soft", "a Soft", 3, 8),
    chest("court_flame_armor", "flame_armor", "Flame Armor", 1, 13),        # pass CG-2 (C6): FF1's Gurgu B5 Flame Armor
    {"id": "ashen_queen", "sprite": "princess", "tint": "#b8573a", "x": 14, "y": 22, "hideIf": WON,
     "dialog": ["A woman in a scorched sun-priest's robe kneels before the altar, her back to you. Ash settles on her "
                "shoulders and does not melt.",
                "Ashen Queen: They built this house to keep the fire. I am the fire now. Come closer and be kept."]},
]
b5.write("Gurgu Volcano B5: the queen's ash court; she waits due south of the stair, before the crystal's altar.",
         {"arrival": [13, 3], "boss": [14, 20]}, table=LOWER, bg="throne_kary", script=SCRIPT,
         extra={"canSave": False,
                "inspect": [{"x": 14, "y": 25, "text": [
                    {"condition": WON, "text": ["The crystal on the altar burns clear and steady, a small sun that "
                                                "gives light without smoke."]},
                    {"text": ["A crystal sits on the altar, dull as a coal gone cold. Something has been drinking "
                              "its fire."]}]}],
                "scriptedEncounters": [{
                    "x": 14, "y": 22, "npc": "ashen_queen", "enemyIds": ["ashen_queen", "fire_lizard"], "flag": WON,
                    "isBoss": True, "postVictoryCutscene": "fir_ashen_falls",
                    "message": "She rises, and keeps rising: six arms unfold from the robe, a serpent's coil pours "
                               "out beneath it, and a salamander crawls from the altar's coals to her side."}]})
print("gurgu-b3, gurgu-b4, gurgu-b5 written")
