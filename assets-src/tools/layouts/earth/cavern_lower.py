"""The Cavern of Earth B4-B5 (docs/WORLD_PLAN.md 4.3, stage S13; ERT-D), original layouts -> assets-src/maps/
cavern-earth-b4..b5.yaml: the crystal undercroft of the Rime Sovereign's old fortress (QUEST 4.9 lore).

  python3 -I assets-src/tools/layouts/earth/cavern_lower.py && python3 -I assets-src/tools/build_map.py cavern-earth-b4 cavern-earth-b5

  cavern-earth-b4  a crystal drift up to a ring of corridors round the fortress's buried keep; the true stair down
                   opens in the north-east room; the north-west room holds a ward circle the Sovereign set for his
                   enemies, which throws whoever steps on it into a pocket sealed inside the keep, whose own ward
                   throws them back to the arrival (both warp pads, rule 43)
  cavern-earth-b5  the throne of crystal: a long approach that doubles back west, east and west again to the throne
                   hall in the north; the Sovereign sits at the top of a one-cell dais stair (rule 37: met single
                   file), and the dais behind him leads east to the crystal's altar

Pass S1 (S1-4b, docs/STEPS_FF1_PLAN.md 4.2): the floors at FF1's size (B1-B5: cells >= 2,144, 28 chests, the mouth to
the Sovereign 368-498 steps, the clear 905-1,225), chance 8/256.

Classic pass tranche B (CS-L240+): on ClassicFloor (cavern_common.Floor, place type `earth_deep`: no more `ar_ice`).
The Rime Sovereign (`lich`) is an NPC before his throne; talking to him starts the fight with two earth elementals
(EARTH_CAVE_COMPLETE); his postVictoryCutscene `ert_lich_falls` sets it again and points to the altar, where his
shade waits (showIf EARTH_CAVE_COMPLETE); the shade's cutscene `ert_earth_crystal` sets EARTH_CRYSTAL_LIT, and the
altar's crystal blazes from then on (a patch: rule 2). B5 is the boss floor: canSave false. The milestones are
EARTH_SEAL_BROKEN (B3's gate), EARTH_CAVE_COMPLETE, EARTH_CRYSTAL_LIT.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cavern_common import WALL, Floor, erc, place, preview, table  # noqa: E402

B4_TABLE = table((3, [("wight", 3, 5)]), (3, [("ogre_mage", 1, 2)]), (2, [("hill_gigas", 1, 2)]),
                 (1, [("sphinx", 1, 1), ("wight", 0, 2)]))
B5_TABLE = table((3, [("earth_elemental", 1, 1)]), (3, [("ogre_mage", 2, 3)]), (2, [("sphinx", 1, 1)]),
                 (2, [("hill_gigas", 1, 1), ("wight", 2, 3)]))
SCRIPT = "earth/cavern_lower.py"
WARD = ["A ward circle of amber studs is set flat in the floor. Its violet runes hum.",
        "The air above it shimmers like heat over stone."]
LICH = (15, 6)
ALTAR = (24, 5)                     # the altar's top-left cell (2x2, lying on the alcove floor under its back wall)
LIT = "EARTH_CRYSTAL_LIT"


def b4() -> Floor:
    r = Floor("cavern-earth-b4", "Cavern of Earth B4", 52, 44, SCRIPT)
    g = r.g
    g.carve(20, 38, 31, 42)                  # the arrival chamber under B3's seal stair
    r.path((19, 40), (11, 40), (11, 31))     # the crystal drift up to the ring
    g.carve(6, 6, 45, 32)                    # the ring ...
    g.rect(9, 9, 42, 29, "W")                # ... round the buried keep
    g.carve(1, 3, 5, 9)                      # the north-west room (the false ward)
    g.carve(46, 3, 50, 9)                    # the north-east stairwell room (the true stair)
    g.carve(18, 15, 33, 22)                  # the pocket sealed inside the keep
    for pts in (((5, 20), (2, 20)), ((46, 22), (50, 22)), ((34, 33), (34, 36)), ((32, 41), (41, 41))):
        r.path(*pts, width=1)                # blind drifts off the ring and the arrival
    for x0, y0, x1, y1 in ((7, 26, 8, 27), (43, 7, 44, 8), (30, 20, 32, 21), (22, 30, 24, 31)):
        g.carve(x0, y0, x1, y1, "%")
    g.faces(2)
    r.stairs_up(28, 36, "cavern-earth-b3", "down")
    r.stairs_down(47, 4, "cavern-earth-b5", "arrival")
    # the false way: the Sovereign's ward for his enemies, a one-way warp into the pocket; the pocket's own ward
    # throws its prisoner back to the arrival (T0's pads: the warp effect, rule 43)
    r.pad(2, 5, "cavern-earth-b4", "pocket", piece="ward_circle", style="purple", w=2, h=2)
    r.pad(31, 16, "cavern-earth-b4", "arrival", piece="ward_circle", style="purple", w=2, h=2)
    for x, y in ((2, 5), (3, 6), (31, 16), (32, 17)):
        r.look(x, y, *WARD)
    for pid, x, y in (("crystal_tall", 8, 5), ("stone_coffin", 44, 5), ("wall_torch", 25, 36), ("wall_chains", 27, 4),
                      ("crystal_cluster", 42, 31), ("skeleton_slumped", 20, 19), ("mine_cart_ore", 23, 19),
                      ("crystal_tall", 21, 37), ("crystal_tall", 30, 37), ("skull", 19, 21),
                      ("bone_pile", 4, 8), ("crystal_cluster", 49, 8)):
        place(r, pid, x, y)
    r.wall_prop("ore_vein", 14, 4, "Amber crystal grows through the rock here in a seam as thick as an arm.",
                "It is warm to the touch, and it pulses, very slowly.")
    r.wall_prop("ore_vein", 37, 4)
    r.wall_prop("timber_shoring", 32, 13, "Rotten shoring props a crack in the pocket's wall.",
                "Someone tried to dig out of here once. The crack goes nowhere.")
    r.floor_prop("rot_seep", 3, 20)
    r.floor_prop("rot_seep", 38, 41)
    r.chest("b4_drift_w", "ether", "an Ether", 2, 20)
    r.chest("b4_drift_e", "hi_potion", "a Hi-Potion", 50, 22)
    r.chest("b4_pocket", "black_robe", "a Black Robe", 18, 22)
    r.chest("b4_stair", "soft", "a Soft", 50, 9)
    r.chest("b4_drift_s", "phoenix_down", "a Phoenix Down", 34, 36)   # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b4_icefall", "potion", "a Potion", 41, 41)
    r.npcs.append({"id": "ert_d_frozen_herald", "sprite": "knight", "tint": "#9fb8d0", "x": 25, "y": 41, "dialog": [
        {"condition": LIT, "text": ["The frost is going out of my joints. My king has let the earth go."]},
        {"text": ["A herald in rimed armour speaks without moving his frozen jaw.",
                  "\"The way down is in the east of the ring. In the west my king set a ward for his enemies.\""]}]})
    print(r.write_earth("Cavern of Earth B4: the crystal ring round the buried keep, its true stair and false ward, "
                        "and the sealed pocket.", {"arrival": [28, 38], "down": [47, 6], "pocket": [20, 16]},
                        B4_TABLE, roots=["pocket"]))
    return r


def b5() -> Floor:
    r = Floor("cavern-earth-b5", "Cavern of Earth B5", 40, 46, SCRIPT)
    g = r.g
    g.carve(14, 38, 21, 43)                  # the arrival chamber
    r.path((13, 40), (4, 40), (4, 30), (34, 30), (34, 18), (18, 18), (18, 14))   # the long cold approach
    g.carve(9, 10, 22, 13)                   # the throne hall's floor, below the dais
    g.carve(15, 7, 15, 9)                    # the dais stair: one cell wide (rule 37), the Sovereign at its head
    g.carve(12, 3, 19, 6)                    # the dais, behind him (the plain floor: the deep set's glowing ground 2 reads as lava)
    g.carve(20, 5, 22, 6)                    # the dais walk east to ...
    g.carve(23, 5, 26, 8)                    # ... the altar alcove
    for pts in (((10, 29), (10, 23)), ((36, 24), (38, 24)), ((28, 17), (28, 11)), ((22, 41), (27, 41))):
        r.path(*pts, width=1)                # blind drifts off the approach
    for x0, y0, x1, y1 in ((4, 34, 5, 35), (25, 30, 27, 31), (34, 22, 35, 23)):
        g.carve(x0, y0, x1, y1, "%")
    g.faces(2)
    r.keep([(15, y) for y in range(6, 11)])
    r.stairs_up(16, 36, "cavern-earth-b4", "down")
    r.prop("crystal_throne", 15, 4, 2, 2)
    for y in (7, 8, 9):
        r.floor_prop("dais_steps", 15, y)
    # the altar: its crystal dull grey until the shade gives it back (EARTH_CRYSTAL_LIT), then blazing (rule 2)
    r.prop("altar_dull", ALTAR[0], ALTAR[1], 2, 2)
    cells = [(ALTAR[0] + i, ALTAR[1] + j) for j in (0, 1) for i in (0, 1)]
    r.patch("ert_d_altar", LIT, cells, terrain=WALL,
            objects=[{"type": "deco", "parts": erc("altar_lit", 2, 2), "x": ALTAR[0], "y": ALTAR[1]}])
    for x, y in cells:                       # it answers from every side (rule 6), in either state
        r.inspect.append({"x": x, "y": y, "text": [
            {"condition": LIT, "text": ["The great crystal on the altar blazes with clear golden light.",
                                        "The rock round it is warm again."]},
            {"text": ["An altar of dark stone. The great crystal in its claw is dull grey, clouded and cold."]}]})
    for pid, x, y in (("crystal_tall", 12, 2), ("crystal_tall", 18, 2), ("wall_torch", 26, 3), ("wall_torch", 7, 28),
                      ("crystal_cluster", 20, 12), ("skull", 13, 12), ("crystal_tall", 10, 9), ("crystal_tall", 21, 9),
                      ("crystal_cluster", 15, 41), ("crystal_cluster", 20, 41), ("bone_pile", 12, 6)):
        place(r, pid, x, y)
    r.wall_prop("ore_vein", 30, 28, "Amber crystal veins the dark rock, glowing faintly.",
                "The glow is weakest here, nearest the throne.")
    r.wall_prop("ore_vein", 24, 16)
    r.floor_prop("rot_seep", 10, 26)
    r.chest("b5_drift_w", "phoenix_down", "a Phoenix Down", 10, 23)
    r.chest("b5_drift_e", "wizard_staff", "a Wizard Staff", 38, 24)
    r.chest("b5_crevasse", "ether", "an Ether", 28, 11)       # pass S1 (S1-4b): FF1's size, more chests
    r.chest("b5_hoarfrost", "hi_potion", "a Hi-Potion", 27, 41)
    r.npcs.append({"id": "ert_d_lich", "sprite": "king", "tint": "#b9d4ec", "x": LICH[0], "y": LICH[1],
                   "hideIf": "EARTH_CAVE_COMPLETE", "dialog": [
                       "A crowned skeleton in plate rimed with frost sits on a throne of crystal at the head of the "
                       "dais stair. Its sockets kindle blue.",
                       "Rime Sovereign: I swore my realm would never end. I took the earth's warmth to keep that oath.",
                       "It is still not enough. Yours will help."]})
    r.npcs.append({"id": "ert_d_altar_shade", "sprite": "king", "tint": "#e4eef8", "x": 24, "y": 7,
                   "showIf": "EARTH_CAVE_COMPLETE", "hideIf": LIT,
                   "cutscene": {"id": "ert_earth_crystal", "onceFlag": LIT, "requiredFlags": ["EARTH_CAVE_COMPLETE"]},
                   "dialog": ["A pale shade of the king kneels at the altar, his hands on a dull grey crystal."]})
    r.encounters_.append({"x": LICH[0], "y": LICH[1], "npc": "ert_d_lich",
                          "enemyIds": ["lich", "earth_elemental", "earth_elemental"], "flag": "EARTH_CAVE_COMPLETE",
                          "isBoss": True, "postVictoryCutscene": "ert_lich_falls",
                          "message": "The Sovereign stands, and the cavern walls bulge: two shapes of living rock tear "
                                     "free to stand at his side."})
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U16): FF1's door rooms, unlocked
    r.room("lich_hall", [(9, 3, 22, 13), (23, 4, 26, 8)], [(18, 14), (19, 14)])
    print(r.write_earth("Cavern of Earth B5: the cold approach round the west side to the throne hall; the dais stair "
                        "to the Sovereign, the crystal's altar behind him.",
                        {"arrival": [16, 38], "boss": [15, 8], "dais": [13, 5]}, B5_TABLE, backdrop="throne_lich", can_save=False,
                        roots=["dais"]))
    return r


if __name__ == "__main__":
    for f in (b4, b5):
        room = f()
        if "--preview" in sys.argv:
            print(room.id)
            print(preview(room))
