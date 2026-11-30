"""Cornelia Castle 1F: the barracks and the treasury dressing (moved out of castle.py, PT3-B0, to keep it under
its line ceiling). Each helper places its room's furniture on the 1F `Room` in the order castle.py did."""
from __future__ import annotations

from common import Room

# PT3-R2 (docs/PLAYTEST_PT3_PLAN.md R1 table L2, D-PT3R-5): FF1's locked treasury, a 3x3 vault in the treasury hall's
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
        f1.tall("bed", x, 4)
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
