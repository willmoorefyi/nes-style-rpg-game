"""The Temple of the Past, floors 4-5, and the shrine of Chaos (docs/WORLD_PLAN.md 4.8, stage S30; PST), original
layouts -> assets-src/maps/past-temple-4.yaml, -5.yaml, past-chaos.yaml.

  python3 -I assets-src/tools/layouts/past/past_lower.py && python3 -I assets-src/tools/build_map.py past-temple-4 past-temple-5 past-chaos

  past-temple-4  a stairwell spiral: three square rings, each plugged just past the point where the ring before it
                 drops in, wind down to a small well room in the middle, where the Hollow Seraph waits by the stair;
                 blind alcoves in the walls between the rings hold chests (the Masamune in the deepest)
  past-temple-5  a hall of eyes: floor 4's stair lands at the west end of a lower hall of piers (S1-4g), which
                 climbs to the south hall's east end; from the south hall two routes climb to the north landing, a
                 colonnade in the west and a chain of three chambers in the east, either side of a wall carved with
                 watching eyes; the Death Eye guards the landing's stair down to the shrine
  past-chaos     the shrine of Chaos: from the vestibule a pillared processional runs up to a blank wall with a
                 painted shadow; the sanctum is entered by the side aisles at its two ends; below the vestibule
                 the fiends' vault keeps four empty plinths (a dead end, S1-4g); no random battles

Classic pass E (CS-L305..): every floor is built by `ClassicFloor` (past_common.Floor). Floor 4's rings are one row
deep at the top and bottom, so every wall between them is a wall top over a 2-row face; the Hollow Seraph stands in
a one-wide gap of the well room, its stair behind it. Floor 5's Death Eye blocks the only way into the stair's alcove,
and the two routes meet under the alcove by a dip in the landing. Chaos sits in a one-wide neck under the sanctum's
dais. The piers and columns are standing columns (props).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from past_common import LOWER, Floor, chest, place  # noqa: E402

SCRIPT = "past/past_lower.py"

# ════════════════════════════ floor 4: the stairwell spiral ════════════════════════════
f4 = Floor("past-temple-4", "Temple of the Past 4", 34, 36, SCRIPT)
g = f4.g
RINGS = [(2, 4, 31, 33), (6, 8, 27, 29), (10, 12, 23, 25)]
for x0, y0, x1, y1 in RINGS:
    g.carve(x0, y0, x1, y0)                      # each ring's top (one row: the walls between are 3 deep) ...
    g.carve(x0, y1, x1, y1)                      # ... bottom ...
    g.carve(x0, y0, x0 + 1, y1)                  # ... west ...
    g.carve(x1 - 1, y0, x1, y1)                  # ... and east sides, two cells wide
for x0, y0, _, _ in RINGS:
    g.rect(x0 + 2, y0, x0 + 3, y0, "W")          # the plug just east of where the ring is entered
    g.carve(x0 + 4, y0 + 1, x0 + 5, y0 + 3)      # the drop into the next ring (or the well room), past the plug
# the well room (CS-L308): the near side west and south of the Hollow Seraph, the far side (the stair) behind it
g.carve(14, 16, 14, 21)
g.carve(15, 20, 16, 21)
g.carve(16, 16, 19, 18)
g.carve(17, 19, 19, 19)
g.carve(16, 19, 16, 19)                          # the Seraph's cell, the only way through
g.carve(32, 18, 32, 18)                          # alcoves: outside the outer ring (blind)
g.carve(16, 34, 16, 34)
g.carve(8, 20, 8, 20)                            # between the second and third rings
g.carve(12, 19, 12, 19)                          # between the third ring and the well (the deepest)
f4.keep([(16, 19), (16, 20)])
g.faces(2)
f4.stairs_up(2, 2, "past-temple-3", "down")
f4.gated_stairs_down(18, 16, "past-temple-5", "arrival", "PAST_SERAPH_DEFEATED")
for pid, x, y in (("ruin_column_rune", 30, 5), ("cage_hanging", 2, 19), ("candelabra", 26, 15),
                  ("wall_torch", 12, 7), ("wall_torch", 20, 32), ("cobweb", 28, 32), ("fiend_brazier", 19, 19)):
    place(f4, pid, x, y)
f4.npcs += [
    chest("spiral_outer_east", "hi_potion", "a Hi-Potion", 32, 18),
    chest("spiral_outer_south", "ether", "an Ether", 16, 34),
    chest("spiral_middle", "phoenix_down", "a Phoenix Down", 8, 20),
    chest("spiral_deep", "masamune", "a Masamune", 12, 19),
]
f4.boss({"id": "past_hollow_seraph", "sprite": "white_wizard", "tint": "#d8d8f0", "x": 16, "y": 19,
         "dialog": ["A winged shape of light hangs above the well, its four blades turning slowly like the hands of a "
                    "clock that has lost its numbers.",
                    "Hollow Seraph: Every road you climbed to reach me in the sky winds down to this well. Fall a "
                    "little further."]},
        ["hollow_seraph_2"], "PAST_SERAPH_DEFEATED", "pst_seraph_falls",
        "The blades stop turning, and every one of them turns toward you.")
f4.look(15, 19, "The well has no bottom you can see. A cold air climbs out of it, smelling of rain on stone, though "
        "no rain has fallen here in two thousand years.")
f4.look(26, 15, "A candelabra of black iron. Every candle on it is lit, and not one of them has burned down.")
f4.look(30, 5, "A column cut with runes that wind round it the way the rings wind round the well. The last rune "
        "points inward.")
# PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U36): the original's door rooms, unlocked
f4.room("well_room", [(14, 16, 19, 21)], [(14, 15), (15, 15)])
f4.write_past("Temple of the Past 4: a stairwell spiral of three rings round a well room; the Hollow Seraph waits "
              "there.", {"arrival": [2, 4], "down": [16, 17], "boss": [15, 20]}, table=LOWER)

# ════════════════════════════ floor 5: the hall of eyes ════════════════════════════
f5 = Floor("past-temple-5", "Temple of the Past 5", 46, 46, SCRIPT)
g = f5.g
g.carve(4, 27, 41, 30)                           # the south hall (from floor 4)
g.carve(4, 6, 9, 26)                             # the west route: the colonnade
g.carve(34, 20, 41, 26)                          # the east route: the first chamber ...
g.carve(37, 17, 38, 19)
g.carve(34, 12, 41, 16)                          # ... the second ...
g.carve(35, 9, 36, 11)
g.carve(34, 6, 41, 8)                            # ... and the third
g.carve(4, 3, 41, 5)                             # the north landing, where the routes meet ...
g.rect(21, 3, 21, 4, "W")                        # ... cut by the stair's alcove (CS-L309): its west wall ...
g.rect(25, 3, 25, 5, "W")                        # ... its east wall ...
g.carve(20, 6, 20, 9)                            # ... and the dip under it that joins the landing's two halves
g.carve(21, 9, 25, 9)
g.carve(26, 6, 26, 9)
g.carve(2, 15, 3, 15)                            # niches: off the colonnade (blind)
g.carve(42, 14, 43, 14)                          # off the second chamber (blind)
g.carve(12, 31, 12, 32)                          # off the south hall (blind)
g.carve(14, 13, 29, 20)                          # the blind chapel inside the wall of eyes (CS-L311: area for the
g.carve(21, 21, 22, 26)                          # walls the conversion thickened), up a passage from the south hall
g.carve(38, 31, 39, 35)                          # S1-4g: the south hall's stair down at its east end ...
g.carve(4, 36, 41, 43)                           # ... to the lower hall (floor 4's stair lands at its west end)
g.carve(20, 3, 20, 5, "_")
g.carve(21, 5, 22, 5, "_")
f5.keep([(21, 5), (22, 5), (23, 5)])
g.faces(2)
f5.stairs_up(5, 34, "past-temple-4", "down")
f5.gated_stairs_down(22, 3, "past-chaos", "arrival", "DEATH_EYE_DEFEATED")
for y in (9, 14, 19, 24):
    f5.column(7, y)
for x in range(9, 38, 4):                        # the lower hall's two rows of piers
    f5.column(x, 38)
    f5.column(x, 42)
for pid, x, y in (("ruin_column_rune", 4, 2), ("sealed_coffin", 41, 2), ("ruin_column_rune", 11, 26),
                  ("wall_torch", 32, 25), ("wall_torch", 18, 2), ("wall_chains", 30, 1), ("fiend_brazier", 5, 15),
                  ("fiend_brazier", 35, 14)):
    place(f5, pid, x, y)
f5.prop("carved_eye", 21, 12, on_wall=True, block=False)
f5.prop("carved_eye", 22, 12, on_wall=True, block=False)
place(f5, "fiend_brazier", 15, 14)
place(f5, "fiend_brazier", 28, 14)
f5.npcs += [
    chest("eyes_colonnade", "hi_potion", "a Hi-Potion", 2, 15),
    chest("eyes_chamber", "ether", "an Ether", 43, 14),
    chest("eyes_hall", "phoenix_down", "a Phoenix Down", 12, 32),
]
for x, y, text in (
        (10, 10, "An eye is carved deep into the wall, its pupil a polished black stone. It is turned toward the stair."),
        (10, 17, "Another carved eye. Its stone pupil has been set off-centre, as if it glanced aside when you "
                 "passed."),
        (10, 23, "The carving here is of an eye half shut. Someone has scratched a tally of days beneath it and "
                 "given up."),
        (33, 14, "Eyes are carved on this wall in a ring, every one of them looking inward at its empty centre.")):
    f5.look(x, y, text)
f5.boss({"id": "past_death_eye", "sprite": "black_wizard", "tint": "#6a5a80", "x": 22, "y": 5,
         "dialog": ["A single great eye, wound in grave cloth, hangs before the stair. It has not blinked since you "
                    "came up the hall.",
                    "The eye's gaze settles on you, and you feel the last few minutes go thin, as if they might be "
                    "taken back."]},
        ["death_eye", "iron_golem"], "DEATH_EYE_DEFEATED", "pst_death_eye_falls",
        "The grave cloth unwinds, and an iron warden clanks out of the wall to stand beside the eye.")
f5.look(21, 12, "Two great eyes are carved over the chapel, side by side. Their pupils have been prised out, and "
        "the sockets are black and empty.")
f5.look(22, 12, "Under the blind eyes a line is cut: \"What it does not see, it cannot take back.\"")
f5.look(20, 7, "The floor dips here under the alcove, worn hollow by feet that went round rather than past the eye.")
f5.write_past("Temple of the Past 5: a hall of eyes; two routes meet at the landing the Death Eye guards.",
              {"arrival": [5, 36], "down": [24, 4], "boss": [20, 5]}, table=LOWER)

# ════════════════════════════ the shrine of Chaos ════════════════════════════
fc = Floor("past-chaos", "Chaos's Shrine", 30, 42, SCRIPT)
g = fc.g
g.carve(4, 26, 25, 29)                           # the vestibule (from floor 5)
g.carve(12, 12, 17, 25)                          # the processional, ending at a blank wall
g.carve(4, 9, 5, 25)                             # the west side aisle ...
g.carve(24, 9, 25, 25)                           # ... and the east, up to the sanctum's two ends
g.carve(4, 3, 25, 8)                             # the sanctum ...
g.rect(11, 3, 11, 4, "W")                        # ... its dais walled at both ends (CS-L309) ...
g.rect(18, 3, 18, 4, "W")
g.rect(11, 5, 18, 7, "W")                        # ... over a 3-row band cut by Chaos's one-wide neck
g.carve(14, 5, 14, 7, "_")
g.carve(2, 6, 3, 6)                              # the sanctum's side niches (blind)
g.carve(26, 6, 27, 6)
g.carve(14, 30, 15, 32)                          # S1-4g: a stair down from the vestibule ...
g.carve(4, 33, 25, 39)                           # ... to the fiends' vault, four empty plinths (a dead end)
g.carve(14, 3, 15, 4, "_")
g.carve(14, 8, 14, 8, "_")
g.carve(14, 12, 15, 25, "_")
fc.keep([(14, 5), (14, 6), (14, 7), (14, 8)])
g.faces(2)
fc.stairs_up(20, 24, "past-temple-5", "down")
for y in (14, 18, 22):
    for x in (12, 17):
        fc.column(x, y)
for x in (9, 20):
    fc.deco([["brazier"]], x, 3)
for x in (6, 11, 18, 23):                        # the vault's plinths, one for each fiend
    fc.prop("fiend_plinth", x, 36, 1, 2)
fc.prop("painted_shadow", 14, 10, 2, 1, on_wall=True, block=False)
for pid, x, y in (("ruin_column_rune", 4, 2), ("ruin_column_rune", 8, 25), ("wall_torch", 25, 1),
                  ("wall_torch", 9, 24), ("fiend_brazier", 16, 4), ("fiend_brazier", 14, 26)):
    place(fc, pid, x, y)
fc.npcs += [
    chest("shrine_west", "ether", "an Ether", 2, 6),
    chest("shrine_east", "phoenix_down", "a Phoenix Down", 27, 6),
]
fc.look(14, 11, "On the blank wall where the processional ends, someone has painted a shadow: a crowned shape with "
        "too many arms, reaching up toward the sanctum.")
fc.look(15, 11, "The paint of the shadow is still wet. It has run down the wall in four thin streaks, one for each of "
        "the fiends.")
fc.look(6, 37, "Four plinths stand under the shrine, each carved for a fiend. They are empty; whatever stood on them "
        "has gone up the stair.")
fc.look(15, 3, "The dais is bare but for a seat of black stone, warm to the touch, as if it had only just been left.")
fc.boss({"id": "past_chaos", "sprite": "king", "tint": "#5b3d84", "x": 14, "y": 5,
         "dialog": ["A robed figure sits in the gap below the sanctum's dais, crowned with a ring of flame that gives "
                    "no heat. Four dim orbs turn slowly about its head.",
                    "Chaos: The fiends fed me from the four corners of the world, and twice you starved me of them. "
                    "Very well. I will make a meal of the ones who did it."]},
        ["chaos"], "CHAOS_DEFEATED", "ending",
        "The crown of flame climbs from its head to the ceiling, and the robed shape rises after it, growing until "
        "the sanctum is too small to hold it.", music="tension")
fc.write_past("Chaos's Shrine: a processional to a blank wall; side aisles climb to the sanctum where Chaos waits.",
              {"arrival": [20, 26], "boss": [14, 7]}, table=[], bg="rim")
print("past-temple-4, past-temple-5, past-chaos written")
