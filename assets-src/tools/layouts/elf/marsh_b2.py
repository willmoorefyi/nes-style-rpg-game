"""Marsh Cave B2 (docs/WORLD_PLAN.md 4.2, stage S5; ELF-D) -> assets-src/maps/marsh-cave-b2.yaml.

  python3 -I assets-src/tools/layouts/elf/marsh_b2.py && python3 -I assets-src/tools/build_map.py marsh-cave-b2

Two halves on one map with a rock spine between them; they are joined only through B1 (each has its own stair up).
West half: the arrival hall, a peat neck straight down to the fog-filled eel pool (or a boardwalk round by the east
wall), and the stair down to B3 beside the pool. East half: the arrival room, a gallery north to the ledge, and the
ledge's boardwalk west to where it has collapsed: the one-way pit to B3; the boat hall off the gallery. Seven
chests, three in the west half and four in the east (pass S1, S1-4a: FF1's size).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marsh_b1 import NOTE  # noqa: E402
from marsh_common import Floor, chest, talk  # noqa: E402

W, H = 64, 46
PIT = [(38, 8), (38, 9)]                 # the collapsed end of the north ledge


def west(f: Floor) -> None:
    g = f.g
    g.rect(3, 8, 18, 16, "-")            # the arrival hall
    g.rect(14, 3, 14, 7, "_")            # the north niche (a dead end)
    g.rect(7, 17, 8, 24, "w")            # the peat neck, straight down to the pool hall
    g.line([(19, 10), (23, 10), (23, 24)], "_", width=1)   # ... or the boardwalk round by the east wall
    g.rect(3, 25, 26, 38, "+")           # the eel pool hall, in fog
    g.rect(8, 28, 17, 34, "≈")           # the eel pool
    g.line([(4, 39), (4, 43)], "_", width=1)             # the drowned alcove (a dead end)
    g.rect(27, 28, 30, 30, "w")          # a peat bay off the pool hall
    g.line([(27, 35), (30, 35), (30, 41)], "_", width=1)  # the old weir walk (a dead end)
    g.rect(24, 15, 24, 16, "_")          # off the boardwalk ...
    g.rect(25, 12, 31, 20, "-")          # ... the eel-keepers' cell


def east(f: Floor) -> None:
    g = f.g
    g.rect(42, 32, 56, 40, "-")          # the arrival room
    g.rect(43, 39, 49, 40, "w")          # its peat corner
    g.line([(41, 37), (36, 37)], "_", width=1)           # the west alcove (a dead end)
    g.rect(50, 41, 50, 43, "_")          # the sump stair (a dead end)
    g.line([(57, 36), (60, 36), (60, 10)], "-", width=2)  # the gallery north to the ledge
    g.rect(38, 8, 61, 9, "_")            # the north ledge's boardwalk
    g.line([(48, 10), (48, 16)], "_", width=1)           # a broken spur off the ledge (a dead end)
    g.rect(56, 21, 59, 22, "_")          # the side cut ...
    g.rect(38, 17, 55, 25, "-")          # ... to the boat hall, where the sunken boat lies
    for x, y in PIT:
        g.set(x, y, "%")                 # where the boardwalk gave way


def build() -> Floor:
    f = Floor("marsh-cave-b2", "Marsh Cave B2", W, H)
    west(f)
    east(f)
    f.g.faces(2)
    f.stairs_up(4, 6, "marsh-cave-b1", "down")               # the west half's stair, back to B1's west bank
    f.stairs_up(48, 30, "marsh-cave-b1", "down_east")        # the east half's stair, back to B1's east bank
    f.stairs_down(19, 34, "marsh-cave-b3", "arrival")        # beside the eel pool, down to the barrow
    f.transitions += [{"x": x, "y": y, "targetMap": "marsh-cave-b3", "targetEntrance": "pit"} for x, y in PIT]
    f.deco([["skulls"]], 11, 14)
    f.deco([["fallen_l", "fallen_r"]], 49, 34)
    f.deco([["vines"]], 12, 22, on_wall=True)
    for x in (46, 54):
        f.deco([["vines"]], x, 6, on_wall=True)
    f.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], 3, 25)
    f.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], 23, 36)
    f.npcs += [
        chest("b2_niche", "phoenix_down", "a Phoenix Down", 14, 3),
        chest("b2_alcove", "mythril_helm", "a Mythril Helm", 4, 43),
        chest("b2_boat", "ether", "an Ether", 38, 21),
        chest("b2_sluice", "power_staff", "a Power Staff", 36, 37),
        chest("b2_weir", "copper_bracelet", "a Copper Bracelet", 30, 41),    # pass S1 (S1-4a): FF1's size
        chest("b2_spur", "hi_potion", "a Hi-Potion", 48, 16),
        chest("b2_sump", "cap", "a Cap", 50, 43),
        {"id": "elf_d_drowned_scout", "sprite": "old_man", "tint": "#9fb8c8", "x": 21, "y": 27, "dialog": talk(
            ["A pale elf sits by the pool, wet to the skin, though no water drips from him.",
             "\"We came down for the king's crown when the marsh took his escort. Three things came up out of the "
             "water below and we did not go back up.\"",
             "\"The east stair from the bog above leads to a ledge that will not hold you. That is the fast way down. "
             "It is not a way back.\""],
            ["The pale elf is gone. A ring of dry stone shows where he sat."])},
    ]
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U10): FF1's door rooms, unlocked
    f.room("eel_keepers", [(25, 12, 31, 20)], [(24, 15), (24, 16)])
    return f


def main() -> None:
    f = build()
    inspect = [{"x": 39, "y": 7, "text": [
        "The boardwalk ends in splinters. Below, a shaft drops into the dark, and something far down drips."]}]
    print(f.write("b2", "Marsh Cave B2: two halves split by the sunken barrow's wall, each with its own stair from "
                        "B1.\n" + NOTE,
                  {"arrival": [4, 8], "arrival_east": [48, 32], "down": [19, 33]},
                  extra={"canSave": False, "inspect": inspect}, roots=["arrival_east"]))


if __name__ == "__main__":
    main()
