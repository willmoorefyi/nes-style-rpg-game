"""The Cavern of Earth B4-B5 (docs/WORLD_PLAN.md 4.3, stage S13; ERT-D), original layouts -> assets-src/maps/
cavern-earth-b4..b5.yaml: the frozen undercroft of the Rime Sovereign's old fortress (QUEST 4.9 lore; the `ice`
remap).

  python3 -I assets-src/tools/layouts/earth/cavern_lower.py && python3 -I assets-src/tools/build_map.py cavern-earth-b4 cavern-earth-b5

  cavern-earth-b4  a frost drift up to a ring of frozen corridors round the fortress's buried keep; two stairwells open
                   off it, the true one in the north-east room and a false one in the north-west room, a one-way pit
                   into a pocket sealed inside the keep, whose only way out is a crack that climbs back to the arrival
  cavern-earth-b5  the throne of frost: a long cold approach that doubles back west, east and west again to the throne
                   hall in the north; the crystal's altar in the alcove beside the throne

Pass S1 (S1-4b, docs/STEPS_FF1_PLAN.md 4.2): the floors at FF1's size (B1-B5: cells >= 2,144, 28 chests, the mouth to
the Sovereign 368-498 steps, the clear 905-1,225), chance 8/256.

The Rime Sovereign (`lich`) is an NPC on his throne; talking to him starts the fight with two earth elementals
(EARTH_CAVE_COMPLETE); his postVictoryCutscene `ert_lich_falls` sets it again and points to the altar, where his
shade waits (showIf EARTH_CAVE_COMPLETE); the shade's cutscene `ert_earth_crystal` sets EARTH_CRYSTAL_LIT. B5 is the
boss floor: canSave false. The milestones are EARTH_SEAL_BROKEN (B3's gate), EARTH_CAVE_COMPLETE, EARTH_CRYSTAL_LIT.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cavern_common import ICE, Room, preview, table  # noqa: E402

B4_TABLE = table((3, [("wight", 3, 5)]), (3, [("ogre_mage", 1, 2)]), (2, [("hill_gigas", 1, 2)]),
                 (1, [("sphinx", 1, 1), ("wight", 0, 2)]))
B5_TABLE = table((3, [("earth_elemental", 1, 1)]), (3, [("ogre_mage", 2, 3)]), (2, [("sphinx", 1, 1)]),
                 (2, [("hill_gigas", 1, 1), ("wight", 2, 3)]))


def b4() -> Room:
    r = Room("cavern-earth-b4", "Cavern of Earth B4", 52, 44)
    g = r.g
    g.carve(20, 38, 31, 42)                  # the arrival chamber under B3's seal stair
    r.path((19, 40), (11, 40), (11, 31))     # the frost drift up to the ring
    g.carve(6, 6, 45, 32)                    # the frozen ring ...
    g.rect(9, 9, 42, 29, "W")                # ... round the buried keep
    g.carve(1, 3, 5, 9)                      # the north-west stairwell room (the false stair)
    g.carve(46, 3, 50, 9)                    # the north-east stairwell room (the true stair)
    g.carve(18, 15, 33, 22)                  # the pocket sealed inside the keep
    for pts in (((5, 20), (2, 20)), ((46, 22), (50, 22)), ((34, 33), (34, 36)), ((32, 41), (41, 41))):
        r.path(*pts, width=1)                # blind drifts off the ring and the arrival
    for x0, y0, x1, y1 in ((7, 26, 8, 27), (43, 7, 44, 8), (30, 20, 32, 21), (22, 30, 24, 31)):
        g.carve(x0, y0, x1, y1, "%")
    g.faces(2)
    r.stairs_up(28, 36, "cavern-earth-b3", "down")
    r.stairs_down(47, 4, "cavern-earth-b5", "arrival")
    r.stairs_down(2, 4, "cavern-earth-b4", "pocket")          # the false stair: a pit into the pocket
    r.transitions += [{"x": x, "y": 15, "targetMap": "cavern-earth-b4", "targetEntrance": "arrival"} for x in (32, 33)]
    r.deco([["vines"]], 32, 13, on_wall=True)                 # the crack the pocket is climbed out by
    for (x, y) in ((21, 39), (30, 39)):
        r.pillar(x, y)
    r.deco([["skulls"]], 19, 21)
    r.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], 25, 6)
    r.chest("b4_drift_w", "ether", "an Ether", 2, 20)
    r.chest("b4_drift_e", "hi_potion", "a Hi-Potion", 50, 22)
    r.chest("b4_pocket", "black_robe", "a Black Robe", 18, 22)
    r.chest("b4_stair", "soft", "a Soft", 50, 9)
    r.chest("b4_drift_s", "phoenix_down", "a Phoenix Down", 34, 36)   # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b4_icefall", "potion", "a Potion", 41, 41)
    r.npcs.append({"id": "ert_d_frozen_herald", "sprite": "knight", "tint": "#9fb8d0", "x": 25, "y": 41, "dialog": [
        {"condition": "EARTH_CRYSTAL_LIT", "text": ["The frost is going out of my joints. My king has let the earth go."]},
        {"text": ["A herald in rimed armour speaks without moving his frozen jaw.",
                  "\"Two stairs lead down from the ring. My king built one of them for his enemies.\""]}]})
    r.write_floor("Cavern of Earth B4: the frozen ring round the buried keep, its two stairwells and the sealed pocket.",
                  {"arrival": [28, 38], "down": [47, 6], "pocket": [20, 16]}, mats=ICE, encounters=B4_TABLE,
                  extra={"no_unreachable_walkable": {"reach_roots": ["pocket"]}, "no_static_chokepoints": False})
    return r


def b5() -> Room:
    r = Room("cavern-earth-b5", "Cavern of Earth B5", 40, 46)
    g = r.g
    g.carve(14, 38, 21, 43)                  # the arrival chamber
    r.path((13, 40), (4, 40), (4, 30), (34, 30), (34, 18), (18, 18), (18, 14))   # the long cold approach
    g.carve(9, 3, 22, 13)                    # the throne hall
    g.carve(23, 4, 26, 8)                    # the altar alcove
    for pts in (((10, 29), (10, 23)), ((36, 24), (38, 24)), ((28, 17), (28, 11)), ((22, 41), (27, 41))):
        r.path(*pts, width=1)                # blind drifts off the approach
    for x0, y0, x1, y1 in ((4, 34, 5, 35), (25, 30, 27, 31), (34, 22, 35, 23)):
        g.carve(x0, y0, x1, y1, "%")
    g.faces(2)
    r.stairs_up(16, 36, "cavern-earth-b4", "down")
    r.deco([["throne_0_0", "throne_0_1"], ["throne_1_0", "throne_1_1"]], 15, 4, fit=True)
    r.deco([["altar_l", "altar_r"]], 24, 4)
    r.deco([["orb_white"]], 26, 4)
    for (x, y) in ((10, 6), (21, 6), (10, 11), (21, 11)):
        r.pillar(x, y)
    for (x, y) in ((15, 41), (20, 41)):
        r.deco([["brazier"]], x, y)
    r.chest("b5_drift_w", "phoenix_down", "a Phoenix Down", 10, 23)
    r.chest("b5_drift_e", "wizard_staff", "a Wizard Staff", 38, 24)
    r.chest("b5_crevasse", "ether", "an Ether", 28, 11)       # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b5_hoarfrost", "hi_potion", "a Hi-Potion", 27, 41)
    r.npcs.append({"id": "ert_d_lich", "sprite": "king", "tint": "#b9d4ec", "x": 15, "y": 6,
                   "hideIf": "EARTH_CAVE_COMPLETE", "dialog": [
                       "A crowned skeleton in plate rimed with frost sits on a throne of ice. Its sockets kindle blue.",
                       "Rime Sovereign: I swore my realm would never end. I took the earth's warmth to keep that oath.",
                       "It is still not enough. Yours will help."]})
    r.npcs.append({"id": "ert_d_altar_shade", "sprite": "king", "tint": "#e4eef8", "x": 24, "y": 6,
                   "showIf": "EARTH_CAVE_COMPLETE", "hideIf": "EARTH_CRYSTAL_LIT",
                   "cutscene": {"id": "ert_earth_crystal", "onceFlag": "EARTH_CRYSTAL_LIT",
                                "requiredFlags": ["EARTH_CAVE_COMPLETE"]},
                   "dialog": ["A pale shade of the king kneels at the altar, his hands on a dull grey crystal."]})
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U16): FF1's door rooms, unlocked
    r.room("lich_hall", [(9, 3, 22, 13), (23, 4, 26, 8)], [(18, 14), (19, 14)])
    r.write_floor("Cavern of Earth B5: the cold approach round the west side to the throne hall; the crystal's altar "
                  "beside the throne.",
                  {"arrival": [16, 38], "boss": [15, 8]}, mats=ICE, encounters=B5_TABLE, background="throne_lich",
                  can_save=False, extra={"scriptedEncounters": [{
                      "x": 15, "y": 6, "npc": "ert_d_lich", "enemyIds": ["lich", "earth_elemental", "earth_elemental"],
                      "flag": "EARTH_CAVE_COMPLETE", "isBoss": True,
                      "postVictoryCutscene": "ert_lich_falls",
                      "message": "The Sovereign stands, and the cavern walls bulge: two shapes of living rock tear "
                                 "free to stand at his side."}]})
    return r


if __name__ == "__main__":
    for f in (b4, b5):
        room = f()
        if "--preview" in sys.argv:
            print(room.id)
            print(preview(room))
    print("cavern-earth-b4, cavern-earth-b5 written")
