"""Cornelia Castle 1F: the barracks and the treasury dressing (moved out of castle.py, PT3-B0, to keep it under
its line ceiling). Each helper places its room's furniture on the 1F `Room` in the order castle.py did."""
from __future__ import annotations

from common import Room

# PT3-R2 (docs/PLAYTEST_PT3_PLAN.md R1 table L2, D-PT3R-5): the original's locked treasury, a 3x3 vault in the treasury hall's
# north-east corner behind a Mystic Key door; the hall, its cellar stair and its guard stay open
VAULT_GATE = Room.door_gate(40, 23, "An iron door seals the royal vault. Its lock is of a curious make no smith here knows.")


def carve_vault(g) -> None:
    """Walls the vault off the treasury hall (before faces()): wall at x 38 and rows 22-23, the passage (40, 22) and
    the door (40, 23) left open (faces() turns rows 22-23 into the hall's back wall)."""
    g.rect(38, 19, 38, 23, "W")
    g.rect(38, 22, 41, 23, "W")
    g.set(40, 22, "-")
    g.set(40, 23, "-")


def dress_barracks(f1) -> None:
    """The barracks: beds, weapon racks, a torch, armour stands and the stores in the south-west corner."""
    for x in (3, 5, 7):
        f1.long_bed(x, 4)
    for x in (3, 6):
        f1.wall([["weapon_rack"]], x, 2)
    f1.wall([["torch"]], 9, 2)
    for (x, y) in [(11, 6), (11, 9)]:
        f1.deco([["armor_stand"]], x, y)
    for (x, y, t) in [(2, 14, "barrel"), (3, 14, "crate"), (2, 13, "barrel")]:
        f1.objects.append({"type": t, "x": x, "y": y})


def dress_treasury(f1) -> None:
    """The treasury, with the stair down to the cellar."""
    f1.wall([["banner"]], 34, 17)
    f1.wall([["torch"]], 39, 17)
    f1.stairs_down(39, 28, "cornelia-castle-cellar", "stairs")
    for (x, y, t) in [(32, 30, "crate"), (33, 30, "barrel"), (39, 21, "crate"), (41, 21, "barrel")]:
        f1.objects.append({"type": t, "x": x, "y": y})
    f1.deco([["armor_stand"]], 32, 19)
    f1.deco([["armor_stand"]], 33, 19)
    f1.wall([["weapon_rack"]], 35, 17)          # not 37: that cell is in the library doorway (CA-4)
    f1.wall([["weapon_rack"]], 40, 17)
    for (x, y) in [(32, 21), (32, 22)]:          # CA-4: clear of the doorway from the hall at (32, 25-26)
        f1.objects.append({"type": "barrel", "x": x, "y": y})
    # CA-7: the gold heap and the crown on its cushion (castle/kit_stairs_lib)
    f1.deco([["gold_heap"]], 36, 22)
    f1.deco([["crown_cushion"]], 40, 19)        # PT3-R2: in the vault, between the two chests
    f1.room("vault", [(39, 19, 41, 21), (40, 22, 40, 22)], [(40, 23)])


def side_rooms_2f(f2) -> None:
    """PT3-R3 (docs/PLAYTEST_PT3_PLAN.md R1 table U5-U8): the original's side rooms of the castle, the four corner rooms of 2F
    (the maid's, the tower guard's, the court mage's and the chapel), each behind an unlocked double door."""
    f2.room("maid_room", [(2, 6, 10, 14)], [(11, 10), (11, 11)])
    f2.room("guard_room", [(33, 6, 41, 14)], [(32, 10), (32, 11)])
    f2.room("study", [(2, 18, 10, 25)], [(11, 21), (11, 22)])
    f2.room("chapel", [(33, 18, 41, 25)], [(32, 21), (32, 22)])


# LANDMARKS (user ruling 2026-12-03): the original's Queen Jane, beside the King on the dais (the plant at (20, 8) gives way).
# No queen field sheet yet: the princess's sheet with a regal tint stands in; the ChatGPT pack is
# $TF_WIP_DIR/archive/job-packs/playtest/art/packs/queen/; imported 2026-12-04 (the user's ChatGPT sheet `queen`).
QUEEN = {"id": "queen", "sprite": "queen", "x": 20, "y": 8,
         "dialog": [{"condition": "AIRSHIP_RAISED",
                     "text": ["Queen Jane: The watch on the tower swears an airship crossed the moon last night.",
                              "If that was you, wave next time. Liora has been on the battlements every evening since."]},
                    {"condition": "BIKKE_DEFEATED",
                     "text": ["Queen Jane: Pravoka writes that its pirates sail for you now. I did laugh, I confess.",
                              "Liora wants to go to sea at once. I have told her: not until you bring the ship home."]},
                    {"condition": "BRIDGE_BUILT",
                     "text": ["Queen Jane: The bridge is whole again. From my window I watch the carts go north.",
                              "Wherever the road takes you, there is a place at our table when it brings you back."]},
                    {"condition": "INTRO_COMPLETE",
                     "text": ["Queen Jane: The builders sing on their way to the river. It is good to hear singing again.",
                              "Liora sleeps through the night now. So, at last, does the King."]},
                    {"condition": "PRINCESS_RESCUED",
                     "text": ["Queen Jane: My daughter, home! Warriors of Light, you have given a mother back her child.",
                              "Go to the King. He will keep his word to you, and I will see that he keeps it gladly."]},
                    {"text": ["I am Jane, Queen of Cornelia. Forgive me; I have not been myself since Garland came.",
                              "He took Liora in the night. She is all the light this castle has.",
                              "Bring my daughter home, Warriors of Light. I beg it as a mother, not a queen."]}]}
