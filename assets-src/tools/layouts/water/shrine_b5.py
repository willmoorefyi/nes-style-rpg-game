"""Sea Shrine B5, the drowned throne (docs/WORLD_PLAN.md 4.6, stage S24; WAT-D) -> assets-src/maps/sea-shrine-b5.yaml.

  python3 -I assets-src/tools/layouts/water/shrine_b5.py && python3 -I assets-src/tools/build_map.py sea-shrine-b5

The bottom of the shrine. The halls' stairwell comes up in the south vestibule (`arrival`), whose corridor runs east
to the sea-walk and north to the east gallery; the library's in the west vestibule (`arrival_west`), whose passage
climbs to the cistern under the court and on up into the east gallery's foot (S1-4e, at FF1's size). A drowned court
fills the middle; two galleries climb its sides, joined across the water by a causeway, to the throne terrace in the
north, where the Drowned Sovereign sits with the sky folk's tablet on his
breast (drowned_sovereign; his fall, `wat_drowned_falls`, lights the water crystal in its socket behind the throne and
gives the slab). Five chests in niches off the terrace, the galleries and the approaches. The boss approach (`canSave: false`).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shrine_common import DONE, NOTE, Floor, chest  # noqa: E402

W, H = 48, 58
KING = (15, 7)                           # the Drowned Sovereign before his throne


def build() -> Floor:
    f = Floor("sea-shrine-b5", "Sea Shrine B5", W, H)
    g = f.g
    g.rect(7, 4, 24, 11, "+")            # the throne terrace, kelp-dark
    g.rect(7, 12, 8, 30, "-")            # the west gallery
    g.rect(23, 12, 24, 30, "-")          # the east gallery
    g.rect(9, 12, 22, 26, "≈")           # the drowned court
    g.rect(9, 18, 22, 19, "_")           # the causeway across it
    # S1-4e: the two approaches at FF1's size. The halls' stair comes up in the south vestibule; a corridor runs east
    # to the sea-walk, which climbs north to the east gallery. The library's stair comes up in the west vestibule; a
    # passage climbs to the cistern, which runs east under the court and up into the east gallery's foot.
    g.rect(13, 49, 18, 51, "-")          # the south vestibule (the halls' stair)
    g.rect(19, 50, 38, 51, "-")          # the south corridor
    g.rect(37, 14, 40, 49, "-")          # the sea-walk
    g.rect(25, 14, 36, 15, "-")          # its landing into the east gallery
    g.rect(2, 52, 7, 55, "-")            # the west vestibule (the library's stair)
    g.rect(2, 33, 3, 51, "-")            # the west passage up to the cistern
    g.rect(4, 33, 33, 37, "-")           # the cistern ...
    for x0 in (11, 22):
        g.rect(x0, 34, x0 + 2, 35, "≈")  # ... and its two wells
    g.rect(32, 30, 33, 32, "-")          # the cistern's stair up ...
    g.rect(25, 30, 31, 31, "-")          # ... into the east gallery's foot
    g.rect(18, 38, 18, 39, "_")          # the cistern's south niche (a dead end)
    g.rect(41, 30, 43, 30, "_")          # the sea-walk's east bay (a dead end)
    g.rect(28, 52, 28, 53, "_")          # the corridor's south niche (a dead end)
    g.rect(4, 8, 6, 8, "_")              # the terrace's west niche (a dead end)
    g.rect(25, 27, 28, 27, "_")          # the east gallery's niche (a dead end)
    g.faces(2)
    f.stairs_up(15, 47, "sea-shrine-b4", "down")             # back up the halls' stair
    f.stairs_up(3, 50, "sea-shrine-b4", "down_west")         # back up the library's stair
    f.deco([["throne_0_0", "throne_0_1"], ["throne_1_0", "throne_1_1"]], 15, 4)
    for x in (8, 23):
        f.deco([["statue_top"], ["statue_bottom"]], x, 4)
    for x, y in ((11, 5), (20, 5), (11, 10), (20, 10)):
        f.deco([["brazier"]], x, y)
    f.deco([["skulls"]], 24, 15)
    f.deco([["fallen_l", "fallen_r"]], 17, 10)
    for x in (10, 21):
        f.deco([["vines"]], x, 32, on_wall=True)
    f.npcs += [
        chest("b5_niche_w", "diamond_shield", "a Diamond Shield", 4, 8),
        chest("b5_niche_e_opal", "opal_gauntlet", "an Opal Gauntlet", 28, 27),
        chest("b5_cistern", "hi_potion", "a Hi-Potion", 18, 39),                     # S1-4e
        chest("b5_seawalk", "ether", "an Ether", 43, 30),
        chest("b5_corridor", "phoenix_down", "a Phoenix Down", 28, 53),
        {"id": "wat_d_sovereign", "sprite": "king", "tint": "#3d6f78", "x": KING[0], "y": KING[1], "hideIf": DONE,
         "dialog": ["A king sits before his throne in robes that move as if a current runs through them. A grey tablet "
                    "hangs on a chain at his breast."]},
    ]
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U24, U25): FF1's door rooms, unlocked
    f.room("south_vestibule", [(13, 49, 18, 51)], [(19, 50), (19, 51)])
    f.room("west_vestibule", [(2, 52, 7, 55)], [(2, 51), (3, 51)])
    return f


def main() -> None:
    f = build()
    inspect = [{"x": 19, "y": 3, "text": [
        {"condition": DONE, "text": ["In the socket behind the throne the water crystal burns a clear sea-blue. The "
                                     "court below is draining, step by step."]},
        {"text": ["A socket in the wall behind the throne holds a crystal the colour of deep water, dark as a "
                  "closed eye."]}]}]
    encounter = {"x": KING[0], "y": KING[1], "npc": "wat_d_sovereign", "enemyIds": ["drowned_sovereign"], "flag": DONE,
                 "isBoss": True, "postVictoryCutscene": "wat_drowned_falls",
                 "message": "The king lifts his head. \"You came down through my sea. Then you know it is calm. Stay, "
                            "and you will never be afraid of a storm again.\""}
    print(f.write("b5", "Sea Shrine B5: the drowned throne; the throne terrace lies north of the south vestibule.\n"
                  + NOTE, {"arrival": [15, 49], "arrival_west": [3, 52], "boss": [KING[0], KING[1] + 2]},
                  extra={"canSave": False, "inspect": inspect, "scriptedEncounters": [encounter]}, throne=True))


if __name__ == "__main__":
    main()
