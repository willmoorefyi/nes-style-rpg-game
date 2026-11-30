"""The Cavern of Earth B1-B3 (docs/WORLD_PLAN.md 4.3, stage S11; ERT-D), original layouts -> assets-src/maps/
cavern-earth-b1..b3.yaml.

  python3 -I assets-src/tools/layouts/earth/cavern_upper.py && python3 -I assets-src/tools/build_map.py cavern-earth-b1 cavern-earth-b2 cavern-earth-b3

  cavern-earth-b1  a split gallery: from the mouth hall a west arm winds north to the stair down to B2, an east arm to
                   a second stair down into the ore annex (a dead end on B2's map); B2's rubble slide lands in an
                   alcove north of the hall
  cavern-earth-b2  a drift down to a loop around a still cave lake; the south cut round to the stair down to B3 in a
                   chamber east of it; a rubble slide on the north shore throws the party back up to B1; the walled-off
                   ore annex in the south-west
  cavern-earth-b3  the vampire's crypt: a bone stair winds down from the arrival to the hall of burial niches, his
                   chamber north of it; the side chamber of the rod seal (keyItemGates, requiredItem rod, permanent,
                   EARTH_SEAL_BROKEN) south of the hall holds the stair to B4

Pass S1 (S1-4b, docs/STEPS_FF1_PLAN.md 4.2): the floors at FF1's size (B1-B3: cells >= 1,155, 18 chests, the mouth to
the vampire 200-270 steps, the clear 639-865), chance 8/256; blind drifts end at the new chests.

The vampire is an NPC on his bier; talking to him starts the fight with three mummies (VAMPIRE_DEFEATED); his
postVictoryCutscene `ert_vampire_falls` gives the ruby (D-W14). B3 is the boss floor: canSave false.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cavern_common import CAVE, Room, preview, table  # noqa: E402

B1_TABLE = table((3, [("mummy", 2, 4)]), (3, [("troll", 1, 3)]), (2, [("cockatrice", 1, 2), ("wight", 1, 2)]),
                 (2, [("wight", 2, 4)]))
B2_TABLE = table((3, [("ochre_jelly", 1, 2), ("troll", 0, 2)]), (3, [("wraith", 1, 3)]), (2, [("cockatrice", 2, 3)]),
                 (1, [("minotaur", 1, 1)]))
B3_TABLE = table((3, [("mummy", 2, 4)]), (3, [("wraith", 2, 3)]), (2, [("wight", 2, 3), ("mummy", 0, 2)]),
                 (1, [("hill_gigas", 1, 1)]), (1, [("minotaur", 1, 2)]))
UP, DOWN = "cavern-earth-b{}", "arrival"


def b1() -> Room:
    r = Room("cavern-earth-b1", "Cavern of Earth B1", 48, 42)
    g = r.g
    g.carve(22, 34, 25, 41)                  # the mouth passage, out to the badlands at the south edge
    g.carve(15, 27, 32, 33)                  # the mouth hall
    g.carve(20, 18, 27, 22, "%")             # the slide alcove (B2's rubble slide lands here)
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
    g.faces(2)
    r.stairs_down(9, 4, "cavern-earth-b2", "arrival")
    r.stairs_down(38, 4, "cavern-earth-b2", "annex")
    r.transitions += [{"x": x, "y": 41, "targetMap": "overworld", "targetEntrance": "ert_earth_cave"} for x in (23, 24)]
    r.deco([["torch"]], 18, 25, on_wall=True)
    r.deco([["torch"]], 29, 25, on_wall=True)
    r.deco([["skulls"]], 31, 28)
    r.deco([["vines"]], 6, 1, on_wall=True)
    r.deco([["fallen_l", "fallen_r"]], 19, 32)
    for x in (35, 44):
        r.objects.append({"type": "crate", "x": x, "y": 3})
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
    r.write_floor("Cavern of Earth B1: the mouth hall, the split gallery and its two stairs down.",
                  {"arrival": [23, 39], "down": [9, 6], "annex_up": [38, 6], "slide": [23, 20]},
                  mats=CAVE, encounters=B1_TABLE)
    return r


def b2() -> Room:
    r = Room("cavern-earth-b2", "Cavern of Earth B2", 52, 46)
    g = r.g
    g.carve(2, 4, 9, 10)                     # the arrival chamber under B1's west stair
    r.path((10, 5), (24, 5), (24, 14))       # the drift east and down to the lake
    g.carve(14, 15, 33, 28)                  # the shore path around the lake
    g.rect(17, 18, 30, 25, "~")              # the cave lake
    g.carve(15, 10, 18, 14, "%")             # the rubble slide up the north shore
    r.path((24, 29), (24, 33), (42, 33), (42, 27))   # the south cut, round to ...
    g.carve(39, 18, 47, 26)                  # ... the stair chamber east of the lake
    for pts in (((30, 35), (30, 40), (36, 40)), ((48, 22), (50, 22)), ((13, 22), (6, 22)), ((34, 20), (37, 20))):
        r.path(*pts, width=1)                # blind cuts, each ending at a chest
    g.carve(2, 30, 10, 38)                   # the ore annex (walled off; only B1's east stair reaches it)
    r.path((6, 39), (6, 42), width=1)
    for x0, y0, x1, y1 in ((8, 35, 9, 36), (31, 26, 33, 28), (45, 24, 46, 25)):
        g.carve(x0, y0, x1, y1, "%")
    g.faces(2)
    r.stairs_up(4, 2, "cavern-earth-b1", "down")
    r.stairs_up(4, 28, "cavern-earth-b1", "annex_up")
    r.stairs_down(43, 19, "cavern-earth-b3", "arrival")
    r.transitions += [{"x": x, "y": 11, "targetMap": "cavern-earth-b1", "targetEntrance": "slide"} for x in (16, 17)]
    r.deco([["skulls"]], 32, 16)
    r.deco([["vines"]], 28, 13, on_wall=True)
    r.deco([["torch"]], 41, 16, on_wall=True)
    for x, y in ((3, 32), (3, 33), (10, 30)):
        r.objects.append({"type": "crate", "x": x, "y": y})
    r.deco([["gold_heap"]], 9, 32)
    r.chest("b2_south_cut", "ether", "an Ether", 36, 40)
    r.chest("b2_stair_cut", "soft", "a Soft", 50, 22)
    r.chest("b2_annex", "mythril_helm", "a Mythril Helm", 2, 38)
    r.chest("b2_annex_shaft", "hi_potion", "a Hi-Potion", 6, 42)
    r.chest("b2_west_shore", "potion", "a Potion", 6, 22)        # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b2_east_shore", "antidote", "an Antidote", 37, 20)
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U13): FF1's door rooms, unlocked
    r.room("annex", [(2, 30, 10, 38)], [(6, 39)])
    r.write_floor("Cavern of Earth B2: the shore path around the cave lake, the slide, and the walled-off ore annex.",
                  {"arrival": [4, 4], "down": [43, 21], "annex": [4, 30]}, mats=CAVE, encounters=B2_TABLE,
                  extra={"no_unreachable_walkable": {"reach_roots": ["annex"]}, "no_static_chokepoints": False})
    return r


def b3() -> Room:
    r = Room("cavern-earth-b3", "Cavern of Earth B3", 48, 40)
    g = r.g
    g.carve(2, 11, 9, 17)                    # the arrival chamber under B2's stair
    r.path((5, 18), (5, 24), (13, 24), (13, 30), (20, 30))   # the bone stair winds down to ...
    g.carve(20, 26, 38, 31)                  # ... the hall of burial niches
    r.path((31, 20), (31, 25))
    g.carve(25, 9, 37, 19)                   # the vampire's chamber, north of the hall
    g.carve(28, 32, 28, 33)                  # the seal's doorway (the keyItemGate is its lower cell)
    g.carve(22, 34, 34, 37)                  # the seal chamber
    for pts in (((21, 25), (21, 21)), ((36, 25), (36, 22)), ((10, 13), (20, 13)), ((6, 26), (6, 33)),
                ((39, 28), (44, 28), (44, 37))):
        r.path(*pts, width=1)                # burial niches and drifts, each ending at a chest
    g.carve(5, 34, 10, 37)                   # an ossuary off the bone stair
    for x0, y0, x1, y1 in ((27, 17, 29, 19), (36, 9, 37, 10), (14, 27, 15, 28)):
        g.carve(x0, y0, x1, y1, "%")
    g.faces(2)
    r.stairs_up(4, 9, "cavern-earth-b2", "down")
    r.stairs_down(23, 35, "cavern-earth-b4", "arrival")
    for x in (27, 29):
        r.statue(x, 34)                      # broken guardians inside the seal's doorway
    r.deco([["altar_l", "altar_r"]], 35, 13)  # the vampire's bier
    for (x, y) in ((27, 10), (35, 18)):
        r.deco([["brazier"]], x, y)
    for x in (23, 27, 34):
        r.deco([["torch"]], x, 24, on_wall=True)
    r.deco([["skulls"]], 5, 35)
    r.deco([["skulls"]], 30, 11)
    r.chest("b3_niche_w", "phoenix_down", "a Phoenix Down", 21, 21)
    r.chest("b3_niche_e", "cabin", "a Cabin", 36, 22)
    r.chest("b3_seal", "falchion", "a Falchion", 33, 35)
    r.chest("b3_drift", "ether", "an Ether", 20, 13)        # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b3_ossuary", "hi_potion", "a Hi-Potion", 10, 37)
    r.chest("b3_charnel", "soft", "a Soft", 44, 37)
    r.npcs.append({"id": "ert_d_vampire", "sprite": "burgher", "tint": "#8a3040", "x": 34, "y": 14,
                   "hideIf": "VAMPIRE_DEFEATED", "dialog": [
                       "A pale young man in a red-lined cape sits up on the bier, licking cold lips.",
                       "Vampire: Living blood, this deep? The ground went dry years ago. I'll have you instead."]})
    r.npcs.append({"id": "ert_d_crypt_ghost", "sprite": "old_man", "tint": "#a9b6c8", "x": 7, "y": 13, "dialog": [
        {"condition": "EARTH_SEAL_BROKEN", "text": [
            "The seal is broken. Below it the cold is older than the crypt. Mind the stairwells in the ring."]},
        {"condition": "VAMPIRE_DEFEATED", "text": [
            "The blood-drinker is ash. But the seal north of the niches still holds, and the rot comes from below it.",
            "Only a sage's rod could break that stone. Ask in the west, beyond the range."]},
        {"text": ["I was a gravedigger here, before the crypt filled with the wrong kind of sleeper.",
                  "He keeps a red stone on his bier, warm as a coal. He likes to hold it while he waits."]}]})
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U14, U15): FF1's door rooms, unlocked
    r.room("vampire_hall", [(25, 9, 37, 19)], [(31, 20), (32, 20)])
    r.room("ossuary", [(5, 34, 10, 37)], [(6, 33)])
    r.write_floor("Cavern of Earth B3: the hall of burial niches, the vampire's chamber east of the arrival, and the "
                  "rod seal's side chamber with the stair down.",
                  {"arrival": [4, 11], "down": [23, 37], "boss": [32, 14]}, mats=CAVE, encounters=B3_TABLE,
                  can_save=False, extra={
                      "keyItemGates": [{"x": 28, "y": 33, "requiredItem": "rod", "flag": "EARTH_SEAL_BROKEN",
                                        "permanent": True, "message": [
                                            {"condition": "item:rod", "text": [
                                                "The rod hums in your hand. The fused stone of the seal cracks along a hair-thin line."]},
                                            {"text": ["A plug of stone, fused smooth as glass, fills the doorway.",
                                                      "Carved over it: \"Sealed by the sages. Opened by their rod alone.\""]}]}],
                      "scriptedEncounters": [{
                          "x": 34, "y": 14, "npc": "ert_d_vampire", "enemyIds": ["vampire", "mummy", "mummy", "mummy"],
                          "flag": "VAMPIRE_DEFEATED", "isBoss": True, "postVictoryCutscene": "ert_vampire_falls",
                          "message": "He rises off the bier in one smooth motion, and three wrapped shapes climb out of "
                                     "the niches behind him."}]})
    return r


if __name__ == "__main__":
    for f in (b1, b2, b3):
        room = f()
        if "--preview" in sys.argv:
            print(room.id)
            print(preview(room))
    print("cavern-earth-b1, cavern-earth-b2, cavern-earth-b3 written")
