"""Marsh Cave B1 (docs/WORLD_PLAN.md 4.2, stage S5; ELF-D) -> assets-src/maps/marsh-cave-b1.yaml.

  python3 -I assets-src/tools/layouts/elf/marsh_b1.py && python3 -I assets-src/tools/build_map.py marsh-cave-b1

A peat bog in a flooded cavern under the fens. Four mud banks stand in black water: the south bank (the way in), the
west and east banks (each with a stair down to its own half of B2) and the north mound, the roof of the drowned
barrow below. Single-plank boardwalks join them in one ring. Peat shoals spread off the banks; one joins the south
bank to the west bank, a short cut that burns. Four dead-end boardwalks end at chests, a fifth at a rotten pier, a
sixth at the sunken shrine isle. Pass S1 (S1-4a, docs/STEPS_ORIG_PLAN.md 4.2): the three floors at the original's size
(cells >= 2,910, 18 chests, entrance to the bier 140-190 steps, the clear 665-899), chance 8/256.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marsh_common import Floor, chest, dress_ar, talk  # noqa: E402

NOTE = ("Concept: a drowned fen cavern under the elven marshes, where the bog seeped down into an old barrow and the "
        "elves laid boardwalks across the black water to reach it.\n"
        "Distinct: four mud banks in a ring of single-plank boardwalks; peat shoals that burn the feet, one of them a "
        "short cut between two banks; two stairs down to two halves of the floor below that never meet there; the "
        "barrow's sunken door showing under the north mound; a rotten pier that leads nowhere.\n"
        "Topology: B1 (2 stairs: west and east) -> B2 west half and B2 east half (not joined on B2); B2 west -> B3 "
        "by stair, one-way pit B2 east -> B3; B3 boss north-west of the arrival.")
W, H = 64, 50
GATE = (31, 32)                          # the bottom-row exit cells, up the bank to the fens


def build() -> Floor:
    f = Floor("marsh-cave-b1", "Marsh Cave B1", W, H, "elf/marsh_b1.py")
    g = f.g
    g.rect(3, 6, 60, 44, "≈")            # the black water (tranche A: its rock knuckles, face blocks standing in the
    #                                      water, are gone; the reeds and the barrow stones stand on the banks)
    g.rect(6, 33, 18, 38, "w")           # the south-west peat shoal
    g.rect(14, 31, 21, 35, "w")          # ... which reaches the south bank: the burning short cut
    g.rect(24, 14, 39, 18, "w")          # the peat skirt below the north mound
    g.rect(43, 33, 56, 38, "w")          # the south-east peat shoal
    g.rect(22, 35, 41, 43, "-")          # the south bank
    g.rect(GATE[0], 44, GATE[1], H - 1, "-")   # the bank up to the fens
    g.rect(5, 21, 16, 30, "-")           # the west bank
    g.rect(46, 21, 58, 30, "-")          # the east bank
    g.rect(20, 6, 43, 13, "-")           # the north mound, the barrow's roof
    g.rect(27, 8, 36, 11, "+")           # the hollow where the barrow breathes up
    g.rect(22, 23, 31, 27, "-")          # the sunken shrine isle (a dead end)
    for pts in (((21, 40), (11, 40), (11, 31)),     # the ring of boardwalks: south -> west
                ((13, 20), (13, 10), (19, 10)),     # west -> north
                ((44, 10), (50, 10), (50, 20)),     # north -> east
                ((52, 31), (52, 40), (42, 40)),     # east -> south
                ((7, 20), (7, 13)),                 # dead end to the west chest
                ((56, 20), (56, 13)),               # dead end to the east chest
                ((17, 41), (17, 44)),               # dead end to the reed bed
                ((46, 9), (46, 6)),                 # dead end to the north-east chest
                ((26, 34), (26, 28)),               # out to the sunken shrine isle
                ((42, 43), (46, 43))):              # the rotten pier
        g.line(list(pts), "_", width=1)
    g.set(46, 43, "%")                   # the pier's broken end
    g.faces(2)
    f.stairs_down(7, 25, "marsh-cave-b2", "arrival")         # the west stair, to B2's west half
    f.stairs_down(54, 25, "marsh-cave-b2", "arrival_east")   # the east stair, to B2's east half
    f.transitions += [{"x": x, "y": H - 1, "targetMap": "overworld", "targetEntrance": "elf_marsh"} for x in GATE]
    f.deco([["fallen_l", "fallen_r"]], 10, 21)
    f.deco([["skulls"]], 26, 42)
    f.deco([["skulls"]], 53, 29)
    for x in (14, 48):
        f.deco([["vines"]], x, 4, on_wall=True)
    f.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], 21, 6)
    f.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], 42, 6)
    # the barrow's roof (tranche A, the marsh pack): its standing stones on the north mound, a coffin the bog pushed up
    for x, y in ((24, 6), (39, 6), (20, 11), (43, 11)):
        f.prop("barrow_stone", x, y, 1, 2)
    f.coffin(37, 12)
    f.coffin(5, 29)
    f.prop("drowned_escort", 47, 22, 2, 1)   # one of the king's lost escort, on the east bank
    for x, y in ((22, 41), (40, 36), (5, 22), (16, 29), (57, 29), (46, 29), (13, 23), (41, 42)):
        f.prop("reeds", x, y)
    dress_ar(f, (("cage_hanging", 37, 5), ("bog_lantern", 28, 41), ("mushrooms_glow", 49, 28),
                 ("bone_pile", 12, 24), ("skull", 37, 42)))
    f.look(37, 6, "An iron cage hangs from the roof on a chain gone green, high over the mound. Its door is open.")
    f.look(28, 42, "A bog lantern on a crooked pole, its glass green with slime. Someone still lights it.",
           "Fenwarden Ysolde's mark is scratched on the pole: a reed in a ring.")
    f.npcs += [
        chest("b1_west_sword", "iron_sword", "an Iron Sword", 7, 13),
        chest("b1_east", "antidote", "an Antidote", 56, 13),
        chest("b1_reed", "tent", "a Tent", 17, 44),               # pass S1 (S1-4a): the original's size, more chests
        chest("b1_north_shield", "iron_shield", "an Iron Shield", 46, 6),
        {"id": "elf_d_fenwarden", "sprite": "guard", "tint": "#7f9a6a", "x": 35, "y": 39, "dialog": talk(
            ["Fenwarden Ysolde: Keep to the planks. The brown shoals look like firm ground, and they eat your boots "
             "and then your feet.", "Both stairs go down to the same hall, the old ones say. They are wrong. The "
             "hall below was split when the barrow sank."],
            # CS-L331 (classic playtest 2026-12-12, rule 45): no pointer to the keep once the guard falls
            ["Fenwarden Ysolde: The water has gone still since you came up. Whatever kept the barrow is quiet."])},
    ]
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U9): the original's door rooms, unlocked
    f.room("south_room", [(22, 23, 31, 27)], [(26, 28)])
    return f


def main() -> None:
    f = build()
    inspect = [{"x": 31, "y": 5, "text": [
        "Under the mound the rock is cut square: a door lintel, carved with reeds, sunk to its shoulders in the bog.",
        "Whatever was buried here, the elves who buried it are long gone. The way in must lie deeper."]}]
    f.inspect += inspect
    print(f.write_marsh("b1", "Marsh Cave B1: a peat bog under the fens; a ring of boardwalks over black water.\n" + NOTE,
                        {"arrival": [GATE[0], H - 3], "down": [7, 27], "down_east": [54, 27]}))


if __name__ == "__main__":
    main()
