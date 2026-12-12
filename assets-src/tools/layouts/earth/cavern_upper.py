"""The Cavern of Earth B1-B3 (docs/WORLD_PLAN.md 4.3, stage S11; ERT-D), original layouts -> assets-src/maps/
cavern-earth-b1..b3.yaml.

  python3 -I assets-src/tools/layouts/earth/cavern_upper.py && python3 -I assets-src/tools/build_map.py cavern-earth-b1 cavern-earth-b2 cavern-earth-b3

  cavern-earth-b1  a split gallery: from the mouth hall a west arm winds north to the stair down to B2, an east arm to
                   a second stair down into the ore annex (a dead end on B2's map); B2's miners' stair comes up in an
                   alcove north of the hall, its shaft caved in behind it
  cavern-earth-b2  a drift down to a loop around a still cave lake; the south cut round to the stair down to B3 in a
                   chamber east of it; a miners' stair on the north shore climbs back up to B1 (one way); the
                   walled-off ore annex in the south-west
  cavern-earth-b3  the vampire's crypt: a bone stair winds down from the arrival to the west hall of burial niches,
                   and a crypt passage climbs from it to his chamber in the north; he waits in a notch of its south
                   wall beside his bier, and the only way on is the charnel stair behind him, down to the east hall and
                   the rod seal (keyItemGates, requiredItem rod, permanent, EARTH_SEAL_BROKEN) over the stair to B4

Pass S1 (S1-4b, docs/STEPS_FF1_PLAN.md 4.2): the floors at FF1's size (B1-B3: cells >= 1,155, 18 chests, the mouth to
the vampire 200-270 steps, the clear 639-865), chance 8/256; blind drifts end at the new chests.

Classic pass tranche B (CS-L240+): on ClassicFloor (cavern_common.Floor, place type `earth_cave`). B3's vampire is met
single file (rule 37, src/sites/mainBoss.ts): the notch's one near cell (34, 13); the east hall, the seal and the stair
down lie behind him. His bier (the ruby glowing on its cushion) goes cold once he falls (a patch on
VAMPIRE_DEFEATED); the seal's fused plug splits open once the rod strikes it (a patch on EARTH_SEAL_BROKEN).

The vampire is an NPC beside his bier; talking to him starts the fight with three mummies (VAMPIRE_DEFEATED); his
postVictoryCutscene `ert_vampire_falls` gives the ruby (D-W14). B3 is the boss floor: canSave false.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cavern_common import GHOST, SEAL_TEXT, WALL, Floor, erc, place, preview, table  # noqa: E402

B1_TABLE = table((3, [("mummy", 2, 4)]), (3, [("troll", 1, 3)]), (2, [("cockatrice", 1, 2), ("wight", 1, 2)]),
                 (2, [("wight", 2, 4)]))
B2_TABLE = table((3, [("ochre_jelly", 1, 2), ("troll", 0, 2)]), (3, [("wraith", 1, 3)]), (2, [("cockatrice", 2, 3)]),
                 (1, [("minotaur", 1, 1)]))
B3_TABLE = table((3, [("mummy", 2, 4)]), (3, [("wraith", 2, 3)]), (2, [("wight", 2, 3), ("mummy", 0, 2)]),
                 (1, [("hill_gigas", 1, 1)]), (1, [("minotaur", 1, 2)]))
SCRIPT = "earth/cavern_upper.py"
LAKE = {"water": {"from": "water_calm", "shade": 0.75}}       # B2's still lake (the earth sets have no water piece)
VAMPIRE = (34, 14)
BIER = (35, 14)                                               # the bier beside him, 2x1 lying
SEAL = (28, 33)                                               # the rod gate (the plug's foot)
DONE = "VAMPIRE_DEFEATED"


def b1() -> Floor:
    r = Floor("cavern-earth-b1", "Cavern of Earth B1", 48, 42, SCRIPT)
    g = r.g
    g.carve(22, 34, 25, 41)                  # the mouth passage, out to the badlands at the south edge
    g.carve(15, 27, 32, 33)                  # the mouth hall
    g.carve(20, 18, 27, 22, "%")             # the climb's alcove (B2's miners' stair comes up here)
    g.carve(23, 23, 24, 26)
    r.path((15, 31), (4, 31), (4, 21), (14, 21), (14, 13), (4, 13), (4, 9))   # the west arm winds north ...
    g.carve(2, 3, 12, 8)                     # ... to the west stair room
    r.path((33, 30), (42, 30), (42, 9))      # the east arm, north to ...
    g.carve(34, 3, 45, 8)                    # ... the annex stair room
    for pts in (((16, 13), (30, 13)), ((8, 33), (8, 39)), ((10, 30), (10, 25)), ((41, 18), (35, 18)),
                ((44, 26), (46, 26)), ((26, 37), (30, 37))):
        r.path(*pts, width=1)                # blind drifts, each ending at a chest
    for x0, y0, x1, y1 in ((29, 32, 31, 33), (4, 26, 5, 27), (42, 14, 43, 15), (16, 27, 17, 28)):
        g.carve(x0, y0, x1, y1, "%")
    g.rect(18, 29, 26, 31, "_", only="-")    # the mouth hall's trodden earth
    g.faces(2)
    r.stairs_down(9, 4, "cavern-earth-b2", "arrival")
    r.stairs_down(38, 4, "cavern-earth-b2", "annex")
    r.transitions += [{"x": x, "y": 41, "targetMap": "overworld", "targetEntrance": "ert_earth_cave"} for x in (23, 24)]
    for x, y in ((18, 25), (29, 25)):
        place(r, "wall_torch", x, y)
    place(r, "skull", 31, 28)
    for pid, x, y in (("crystal_tall", 4, 2), ("stalagmite", 42, 2), ("wall_torch", 21, 11), ("cobweb", 38, 16),
                      ("mine_cart_ore", 30, 29), ("crystal_cluster", 6, 7), ("bone_pile", 21, 29), ("barrels", 41, 7),
                      ("barrels", 35, 3), ("barrel_tipped", 44, 3)):
        place(r, pid, x, y)
    r.wall_prop("timber_shoring", 23, 16, "Old pit shoring over a shaft choked with fresh rubble.",
                "The miners' stair you climbed has caved in behind you. There is no way back down it.")
    r.wall_prop("ore_vein", 36, 1)
    r.wall_prop("ore_vein", 12, 19)
    r.wall_prop("timber_shoring", 26, 11)
    r.wall_prop("timber_shoring", 40, 1)
    r.floor_prop("rot_seep", 24, 13)
    r.floor_prop("rot_seep", 8, 36)
    r.chest("b1_drift_w", "hi_potion", "a Hi-Potion", 30, 13)
    r.chest("b1_drift_e", "phoenix_down", "a Phoenix Down", 35, 18)
    r.chest("b1_ore", "tent", "a Tent", 8, 39)
    r.chest("b1_seam", "soft", "a Soft", 10, 25)          # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b1_crawl", "potion", "a Potion", 46, 26)
    r.chest("b1_mouth", "antidote", "an Antidote", 30, 37)
    r.npcs.append({"id": "ert_d_prospector", "sprite": "farmer", "tint": "#9c8a6e", "x": 27, "y": 30, "dialog": [
        {"condition": "VAMPIRE_DEFEATED", "text": [
            "The thing in the crypt is dead? Then I'll dig the annex again. The ore down there is still warm."]},
        {"text": ["Two stairs, two ways. The west one goes on down to the lake. The east one only to the old ore annex.",
                  "Below the lake there's a crypt. Something there drinks the life out of the ground. Melmond feels it."]}]})
    print(r.write_earth("Cavern of Earth B1: the mouth hall, the split gallery and its two stairs down.",
                        {"arrival": [23, 39], "down": [9, 6], "annex_up": [38, 6], "slide": [23, 20]}, B1_TABLE))
    return r


def b2() -> Floor:
    r = Floor("cavern-earth-b2", "Cavern of Earth B2", 52, 46, SCRIPT)
    r.mats = {**r.mats, **LAKE}
    g = r.g
    g.carve(2, 4, 9, 10)                     # the arrival chamber under B1's west stair
    r.path((10, 5), (24, 5), (24, 14))       # the drift east and down to the lake
    g.carve(14, 15, 33, 28)                  # the shore path around the lake
    g.rect(17, 18, 30, 25, "≈")              # the cave lake
    g.carve(15, 10, 18, 14, "%")             # the rubble shore under the miners' stair
    r.path((24, 29), (24, 33), (42, 33), (42, 27))   # the south cut, round to ...
    g.carve(39, 18, 47, 26)                  # ... the stair chamber east of the lake
    for pts in (((30, 35), (30, 40), (36, 40)), ((48, 22), (50, 22)), ((13, 22), (6, 22)), ((34, 20), (37, 20))):
        r.path(*pts, width=1)                # blind cuts, each ending at a chest
    g.carve(2, 30, 10, 38)                   # the ore annex (walled off; only B1's east stair reaches it)
    r.path((6, 39), (6, 42), width=1)
    for x0, y0, x1, y1 in ((8, 35, 9, 36), (31, 26, 33, 28), (45, 24, 46, 25)):
        g.carve(x0, y0, x1, y1, "%")
    g.rect(3, 32, 9, 37, "_", only="-")      # the annex's packed spoil
    g.faces(2)
    r.stairs_up(4, 2, "cavern-earth-b1", "down")
    r.stairs_up(4, 28, "cavern-earth-b1", "annex_up")
    r.stairs_down(43, 19, "cavern-earth-b3", "arrival")
    r.stairs_up(16, 8, "cavern-earth-b1", "slide")           # the miners' stair up to B1's alcove (one way)
    r.look(15, 10, "Worn miners' steps climb into the roof above the rubble.",
           "Dust trickles down them. They look as if they would bear one climb, and not another.")
    place(r, "skull", 32, 16)
    place(r, "wall_torch", 41, 16)
    for pid, x, y in (("crystal_tall", 21, 14), ("stalagmite", 31, 14), ("wall_torch", 23, 3), ("wall_chains", 8, 28),
                      ("mine_cart_gold", 26, 27), ("crystal_cluster", 40, 24), ("skull", 16, 18),
                      ("mushrooms_glow", 46, 22), ("barrels", 3, 32), ("barrels", 10, 30)):
        place(r, pid, x, y)
    r.wall_prop("ore_vein", 6, 28, "A seam of copper and gold ore, half dug out.",
                "The picks stopped when the crypt below began to stir.")
    r.wall_prop("timber_shoring", 9, 28)
    r.wall_prop("ore_vein", 44, 16)
    r.wall_prop("timber_shoring", 28, 13)
    r.floor_prop("rot_seep", 33, 40)
    r.floor_prop("rot_seep", 9, 22)
    r.look(23, 25, "The lake is black and perfectly still.", "Something pale lies on the bottom, out of reach.")
    r.chest("b2_south_cut", "ether", "an Ether", 36, 40)
    r.chest("b2_stair_cut", "soft", "a Soft", 50, 22)
    r.chest("b2_annex", "mythril_helm", "a Mythril Helm", 2, 38)
    r.chest("b2_annex_shaft", "hi_potion", "a Hi-Potion", 6, 42)
    r.chest("b2_west_shore", "potion", "a Potion", 6, 22)        # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b2_east_shore", "antidote", "an Antidote", 37, 20)
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U13): FF1's door rooms, unlocked
    r.room("annex", [(2, 30, 10, 38)], [(6, 39)])
    print(r.write_earth("Cavern of Earth B2: the shore path around the cave lake, the miners' stair, and the "
                        "walled-off ore annex.", {"arrival": [4, 4], "down": [43, 21], "annex": [4, 30]}, B2_TABLE,
                        roots=["annex"]))
    return r


def b3() -> Floor:
    r = Floor("cavern-earth-b3", "Cavern of Earth B3", 48, 40, SCRIPT)
    g = r.g
    g.carve(2, 11, 9, 17)                    # the arrival chamber under B2's stair
    r.path((5, 18), (5, 24), (13, 24), (13, 30), (20, 30))   # the bone stair winds down to ...
    g.carve(20, 26, 25, 30)                  # ... the west hall of burial niches
    g.carve(25, 15, 25, 25)                  # the crypt passage, single file, north to ...
    g.carve(25, 9, 37, 13)                   # ... the vampire's chamber
    g.carve(25, 14, 32, 14)
    g.carve(*VAMPIRE, *VAMPIRE)              # his notch in the chamber's south wall: one near cell, (34, 13)
    g.carve(BIER[0], BIER[1], BIER[0] + 1, BIER[1])           # the bier beside him (a lying prop: both cells block)
    g.carve(34, 15, 34, 25)                  # the charnel stair behind him, down to ...
    g.carve(28, 26, 38, 30)                  # ... the east hall
    g.carve(28, 31, 28, 33)                  # the seal's doorway (the keyItemGate is its lowest cell)
    g.carve(22, 34, 34, 37)                  # the seal chamber
    for pts in (((21, 25), (21, 21)), ((36, 25), (36, 22)), ((10, 13), (20, 13)), ((6, 26), (6, 33)),
                ((39, 28), (44, 28), (44, 37))):
        r.path(*pts, width=1)                # burial niches and drifts, each ending at a chest
    g.carve(5, 34, 10, 37)                   # an ossuary off the bone stair
    for x0, y0, x1, y1 in ((27, 10, 28, 11), (36, 9, 37, 10), (14, 27, 15, 28)):
        g.carve(x0, y0, x1, y1, "%")
    g.rect(26, 9, 33, 12, "_", only="-")     # the chamber's trodden floor
    g.faces(2)
    r.keep([(25, y) for y in range(14, 27)] + [(34, y) for y in range(13, 27)] + [(28, y) for y in range(30, 35)])
    r.stairs_up(4, 9, "cavern-earth-b2", "down")
    r.stairs_down(23, 35, "cavern-earth-b4", "arrival")
    for x in (27, 29):
        place(r, "skeleton_slumped", x, 34)  # the sages' guards, fallen inside the seal's doorway
    # the bier: the ruby glows on its cushion until the vampire falls (rule 2: the state shows)
    r.prop("bier_ruby", BIER[0], BIER[1], 2, 1)
    r.patch("ert_d_bier", DONE, [BIER, (BIER[0] + 1, BIER[1])], terrain=WALL,
            objects=[{"type": "deco", "parts": erc("bier_empty", 2, 1), "x": BIER[0], "y": BIER[1]}])
    r.inspect.append({"x": BIER[0] + 1, "y": BIER[1], "text": [
        {"condition": DONE, "text": ["A stone bier under a crimson pall. The cushion at its head is empty.",
                                     "The cape lies on it in a drift of grey ash."]},
        {"text": ["A stone bier under a crimson pall. On a cushion at its head a red stone glows like a coal."]}]})
    # the seal: a plug of fused stone, split open once the rod strikes it
    r.prop("seal_plug", SEAL[0], SEAL[1] - 1, 1, 2, block=False)
    r.patch("ert_d_seal", "EARTH_SEAL_BROKEN", [(SEAL[0], SEAL[1] - 1), SEAL],
            objects=[{"type": "deco", "parts": erc("seal_broken", 1, 2), "x": SEAL[0], "y": SEAL[1] - 1,
                      "block": False}])
    for x, y in ((27, 8), (31, 8), (36, 8), (29, 24), (38, 24)):
        place(r, "wall_torch", x, y)
    place(r, "skull", 5, 35)
    place(r, "skull", 30, 11)
    for pid, x, y in (("bar_gate", 16, 11), ("stalagmite", 35, 8), ("crystal_tall", 9, 33), ("cobweb", 12, 12),
                      ("cage_floor", 31, 27), ("crystal_cluster", 29, 10), ("bone_pile", 36, 27)):
        place(r, pid, x, y)
    for x in (23, 30, 32):                   # the burial niches of the two halls (and of the chamber), clear of the ways in
        r.wall_prop("burial_niche", x, 24)
    for x in (26, 29, 33):
        r.wall_prop("burial_niche", x, 7)
    for x, y in [(5, 20), (5, 22), (9, 24), (13, 27), (17, 30), (25, 17), (25, 20), (25, 23)]:
        r.floor_prop("bone_paving", x, y)
    for y in range(16, 26, 2):               # the charnel stair is paved with the dead
        r.floor_prop("bone_paving", 34, y)
    r.floor_prop("rot_seep", 41, 28)
    r.chest("b3_niche_w", "phoenix_down", "a Phoenix Down", 21, 21)
    r.chest("b3_niche_e", "cabin", "a Cabin", 36, 22)
    r.chest("b3_seal", "falchion", "a Falchion", 33, 35)
    r.chest("b3_drift", "ether", "an Ether", 20, 13)        # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b3_ossuary", "hi_potion", "a Hi-Potion", 10, 37)
    r.chest("b3_charnel", "soft", "a Soft", 44, 37)
    r.npcs.append({"id": "ert_d_vampire", "sprite": "burgher", "tint": "#8a3040", "x": VAMPIRE[0], "y": VAMPIRE[1],
                   "hideIf": DONE, "dialog": [
                       "A pale young man in a red-lined cape rises from beside his bier, licking cold lips.",
                       "Vampire: Living blood, this deep? The ground went dry years ago. I'll have you instead."]})
    r.npcs.append({"id": "ert_d_crypt_ghost", "sprite": "old_man", "tint": "#a9b6c8", "x": 7, "y": 13, "dialog": GHOST})
    r.gates.append({"x": SEAL[0], "y": SEAL[1], "requiredItem": "rod", "flag": "EARTH_SEAL_BROKEN", "permanent": True,
                    "message": SEAL_TEXT})
    r.encounters_.append({"x": VAMPIRE[0], "y": VAMPIRE[1], "npc": "ert_d_vampire",
                          "enemyIds": ["vampire", "mummy", "mummy", "mummy"], "flag": DONE, "isBoss": True,
                          "postVictoryCutscene": "ert_vampire_falls",
                          "message": "He rises in one smooth motion, and three wrapped shapes climb out of the niches "
                                     "behind him."})
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U14, U15): FF1's door rooms, unlocked; tranche B: the hall's doors are the
    # crypt passage and the charnel stair, on the rect's south border
    r.room("vampire_hall", [(25, 9, 37, 19)], [(25, 20), (34, 20)])
    r.room("ossuary", [(5, 34, 10, 37)], [(6, 33)])
    print(r.write_earth("Cavern of Earth B3: the halls of burial niches, the vampire's chamber north of them, and the "
                        "rod seal behind him with the stair down.",
                        {"arrival": [4, 11], "down": [23, 37], "boss": [32, 14], "charnel": [34, 17]}, B3_TABLE,
                        can_save=False, roots=["charnel"]))
    return r


if __name__ == "__main__":
    for f in (b1, b2, b3):
        room = f()
        if "--preview" in sys.argv:
            print(room.id)
            print(preview(room))
