"""Sea Shrine B5, the drowned throne (docs/WORLD_PLAN.md 4.6, stage S24; WAT-D) -> assets-src/maps/sea-shrine-b5.yaml.

  python3 -I assets-src/tools/layouts/water/shrine_b5.py && python3 -I assets-src/tools/build_map.py sea-shrine-b5

The bottom of the shrine. The halls' stairwell comes up in the south vestibule (`arrival`), whose corridor runs east
to the sea-walk and north to the east gallery; the library's in the west vestibule (`arrival_west`), whose passage
climbs to the cistern under the court and on up into the east gallery's foot (S1-4e, at the original's size). A drowned court
fills the middle; two galleries climb its sides, joined across the water by a causeway, to the throne terrace in the
north, where the Drowned Sovereign sits with the sky folk's tablet on his
breast (drowned_sovereign; his fall, `wat_drowned_falls`, lights the water crystal in its socket behind the throne and
gives the slab). Five chests in niches off the terrace, the galleries and the approaches. The boss approach (`canSave: false`).

Classic pass D (CS-L285, rule 37): the throne terrace is now a throne room, walled off from the drowned court; the
only way in is a narrow causeway that leaves the west gallery's head, runs east along the throne room's wall and
turns north to the king's doorway (the court's cross causeway lies low, by its south end), so the Drowned Sovereign is met single file on it (the boss check, src/sites/mainBoss.ts)
and the throne, the crystal's socket, the sea folk's pearls and the terrace niche lie behind him (the niche's chest
stands in the court's west gallery now: a chest behind a single-file boss cannot be talked to from an entrance). His cell and the `boss` entrance
are mainline's; the court's water reaches two rows further north, where the terrace used to be.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shrine_common import DONE, NOTE, WALL, Floor, chest, place, ssh  # noqa: E402

W, H = 48, 58
KING = (15, 7)                           # the Drowned Sovereign before his throne
COIL = [(9, 11), (10, 11), *[(10, y) for y in range(12, 16)], (11, 15), (12, 15), *[(12, y) for y in range(11, 15)],
        (13, 11), (14, 11), *[(KING[0], y) for y in range(KING[1] + 1, 12)]]     # the king's causeway (CS-L285)


def build() -> Floor:
    f = Floor("sea-shrine-b5", "Sea Shrine B5", W, H)
    g = f.g
    g.rect(4, 4, 24, 6, "+")             # the throne room, on its shell mosaic (CS-L285)
    g.rect(4, 7, 4, 8, "_")              # its west niche (a dead end; the chest's mainline cell)
    g.rect(KING[0], KING[1], KING[0], KING[1], "_")   # the king's doorway, in the throne room's south wall
    g.rect(9, 10, 22, 26, "≈")           # the drowned court, up to the throne room's wall
    g.rect(7, 10, 8, 30, "-")            # the west gallery
    g.rect(23, 10, 24, 30, "-")          # the east gallery
    g.rect(9, 22, 22, 23, "_")           # the causeway across the court (CS-L285: low, by the court's south end)
    # the king's causeway (CS-L285): off the west gallery's head it winds over the water like a drowned stair-rail,
    # down and up again, then along the throne room's wall and north to his doorway (single file)
    for x, y in COIL:
        g.set(x, y, "_")
    # S1-4e: the two approaches at the original's size. The halls' stair comes up in the south vestibule; a corridor runs east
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
    g.rect(23, 31, 33, 32, "-")          # the cistern's north bay, open to the east gallery's foot (CS-L285: a
                                         # 3-row wall under the gallery's niche)
    g.rect(18, 38, 18, 39, "_")          # the cistern's south niche (a dead end)
    g.rect(41, 30, 43, 30, "_")          # the sea-walk's east bay (a dead end)
    g.rect(28, 52, 28, 53, "_")          # the corridor's south niche (a dead end)
    g.rect(25, 27, 28, 27, "_")          # the east gallery's niche (a dead end)
    g.faces(2)
    f.stairs_up(15, 47, "sea-shrine-b4", "down")             # back up the halls' stair
    f.stairs_up(3, 50, "sea-shrine-b4", "down_west")         # back up the library's stair
    f.put("coral_throne", 15, 4, 2, 2)                       # the drowned throne
    for x in (8, 22):
        f.put("mermaid_statue", x, 3, 1, 2)                  # the sea queens either side of it
    for x in (11, 20, 6, 24):
        f.put("shell_brazier", x, 6)
    f.put("pearl_hoard", 13, 4)
    f.put("pearl_hoard", 18, 4)
    f.put("crystal_dark", 19, 2, 1, 2)                       # the water crystal's socket behind the throne (CS-L289)
    f.patch("ssh_crystal_lit", DONE, [(19, 2), (19, 3)], ground="F",
            objects=[{"type": "deco", "parts": ssh("crystal_lit", 1, 2), "x": 19, "y": 2, "on_wall": True}])
    f.exit_pad(19, 4, DONE)                                  # CS-L344 (rule 46): once the crystal burns, a pad out to the shrine
    f.put("drowned_bones", 24, 15)
    for x in (10, 21):
        f.put("kelp_wall", x, 31, 1, 2)
    for pid, x, y in (("kelp", 18, 48), ("candelabra", 13, 48), ("coral_pink", 6, 55)):
        place(f, pid, x, y)                                  # the AR dressing (was props_ar_dress/sea_shrine.py)
    f.npcs += [
        chest("b5_niche_w", "diamond_shield", "a Diamond Shield", 7, 10),    # CS-L288: was the niche (4, 8)
        chest("b5_niche_e_opal", "opal_gauntlet", "an Opal Gauntlet", 28, 27),
        chest("b5_cistern", "hi_potion", "a Hi-Potion", 18, 39),                     # S1-4e
        chest("b5_seawalk", "ether", "an Ether", 43, 30),
        chest("b5_corridor", "phoenix_down", "a Phoenix Down", 28, 53),
        {"id": "wat_d_sovereign", "sprite": "king", "tint": "#3d6f78", "x": KING[0], "y": KING[1], "hideIf": DONE,
         "dialog": ["A king sits before his throne in robes that move as if a current runs through them. A grey tablet "
                    "hangs on a chain at his breast."]},
    ]
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U24, U25): the original's door rooms, unlocked
    f.room("south_vestibule", [(13, 49, 18, 51)], [(19, 50), (19, 51)])
    f.room("west_vestibule", [(2, 52, 7, 55)], [(2, 51), (3, 51)])
    return f


def main() -> None:
    f = build()
    f.inspect.append({"x": 19, "y": 3, "text": [
        {"condition": DONE, "text": ["In the socket behind the throne the water crystal burns a clear sea-blue. The "
                                     "court below is draining, step by step."]},
        {"text": ["A socket in the wall behind the throne holds a crystal the colour of deep water, dark as a "
                  "closed eye."]}]})
    f.look(15, 12, "A causeway no wider than a man runs north over the drowned court to the king's door.",
           "The water on either side is very still, and very deep.")
    f.keep([KING, *COIL])
    f.encounters_.append({"x": KING[0], "y": KING[1], "npc": "wat_d_sovereign", "enemyIds": ["drowned_sovereign"],
                          "flag": DONE, "isBoss": True, "postVictoryCutscene": "wat_drowned_falls",
                          "preBattleMusic": "tension",
                          "message": "The king lifts his head. \"You came down through my sea. Then you know it is "
                                     "calm. Stay, and you will never be afraid of a storm again.\""})
    print(f.write_shrine("b5", "Sea Shrine B5: the drowned throne; the throne room lies north of the south "
                               "vestibule, over the king's causeway.\n" + NOTE,
                         {"arrival": [15, 49], "arrival_west": [3, 52], "boss": [KING[0], KING[1] + 2]},
                         # CS-L285: the throne room behind the king is a reach root (it is reached past him)
                         extra={"canSave": False, "no_static_chokepoints": False}, throne=True,
                         roots=["arrival", "arrival_west", [KING[0], KING[1] - 1]]))


if __name__ == "__main__":
    main()
