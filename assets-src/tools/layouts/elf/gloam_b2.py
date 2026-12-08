"""The Gloam Caverns B2, the Pockets (docs/CLASSIC_SITES_PLAN.md 7.1 site 8, cs08; band B3) ->
assets-src/maps/elf-gloam-b2.yaml.

  python3 -I assets-src/tools/layouts/elf/gloam_b2.py && python3 -I assets-src/tools/build_map.py elf-gloam-b2

Four closed caves under the Rim's four shafts, which never touch: the Throat's guano cave, the Well's dripping pool,
the narrow Chimney and the wide Gullet. Each holds a chest and a prisoner's rope that climbs, one way, to its own
cell of the gaolers' gallery on B1. Only the Gullet goes on down: the Last Drop to the Gaoler's cells (B3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_elf_common import GLOAM_B2, OUT, SiteFloor, chest, cs2, place, table_lines  # noqa: E402

N = 8
NOTE = ("Concept: the four pockets the keep's shafts emptied into, each for its own kind of prisoner, and the "
        "ropes the prisoners left knotted up the walls.\n"
        "Distinct: four separate caves, each with a landing heap of rubble and bones under its shaft: a bat-loud guano "
        "cave, a dripping pool, a tall narrow chimney and the wide Gullet with the Last Drop in its floor.\n"
        "Topology: the Throat, the Well and the Chimney are dead ends whose ropes climb to B1's gallery; the Gullet's "
        "rope climbs there too, and its Last Drop falls to B3 (one-way).")
W, H = 44, 34
B1 = "elf-gloam-b1"
LANDINGS = {"throat": (5, 4), "well": (18, 4), "chimney": (31, 4), "gullet": (20, 19)}
ROPES = {"g_throat": (9, 1), "g_well": (24, 1), "g_chimney": (34, 1), "g_gullet": (34, 15)}   # (x, top face row)
LAST_DROP = (8, 26)


def rope(f: SiteFloor, x: int, y: int, to: str) -> None:
    """A prisoner's rope down a 2-row wall face: its foot (the face's lower row) climbs to B1's gallery, one way."""
    f.deco(cs2("rope_ladder", 1, 2), x, y, on_wall=True, walkable_rows=[1])
    f.transitions.append({"x": x, "y": y + 1, "targetMap": B1, "targetEntrance": to})
    f.look(x, y + 1, "A prisoner's rope, knotted every arm's length, climbs to a crack in the roof.",
           "You could climb it. Whether it would hold the way down is another matter.")


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-gloam-b2", "The Gloam B2", W, H, script="elf/gloam_b2.py", place="cavern",
                  exit_to=(OUT, "elf_gloam"))
    g = f.g
    for r in ((2, 3, 11, 9),                                # the Throat
              (16, 3, 26, 9),                               # the Well
              (31, 3, 36, 12),                              # the Chimney
              (3, 17, 40, 22), (5, 23, 22, 29), (28, 23, 38, 27)):   # the Gullet
        g.carve(*r, "-")
    for x0, y0, x1, y1 in ((19, 5, 22, 7),):                # the Well's dripping pool
        g.rect(x0, y0, x1, y1, "≈")
    for x, y in ((3, 8), (25, 8), (35, 11), (39, 21), (6, 28), (37, 26)):
        g.set(x, y, "%")
    g.faces(2)
    for x, y in LANDINGS.values():
        f.deco(cs2("shaft_landing"), x, y, walkable_rows=[0])
    for to, (x, y) in ROPES.items():
        rope(f, x, y, to)
    f.deco(cs2("shaft_small"), *LAST_DROP, walkable_rows=[0])
    f.transitions.append({"x": LAST_DROP[0], "y": LAST_DROP[1], "targetMap": "elf-gloam-b3", "targetEntrance": "landing"})
    f.look(LAST_DROP[0] + 1, LAST_DROP[1] - 1, "A last shaft drops through the Gullet's floor into deeper dark.",
           "Old chains run over its lip and down. The Gaoler's cells, the ledger said.")
    f.look(6, 5, "You landed in a heap of rubble and old bones. Grey light falls from the shaft far above.",
           "There is no climbing back that way. This was the thieves' pocket.")
    f.look(17, 5, "Water drips from the roof into a black pool. The debtors were dropped here.",
           "Someone has scratched sums on the wall, over and over, never coming out even.")
    f.look(32, 6, "The Chimney is a tall, narrow slot in the rock. The deserters were dropped here.",
           "Boots and buckles lie in the rubble, and a broken spear.")
    f.look(21, 20, "The Gullet: the widest pocket, and the deepest. The murderers were dropped here.",
           "A chain runs along the floor toward a darker hole in the west.")
    f.wall(cs2("bat_roost"), 4, 2)
    for x, y in ((9, 7), (30, 24), (12, 18)):
        f.deco(cs2("guano_heap"), x, y)
    place(f, "bone_pile", 16, 27)
    place(f, "skull", 35, 7)
    place(f, "stalagmite", 14, 21)
    place(f, "wall_chains", 26, 15)
    f.npcs += [{"id": "cs08_bat_throat", "sprite": "bat", "x": 7, "y": 7, "wander": True,
                "dialog": ["The bat squeaks and flits off into the dark."]},
               chest(N, "throat", 3, 6), chest(N, "well", 25, 4), chest(N, "chimney", 33, 11),
               chest(N, "gullet", 37, 24)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {name: list(c) for name, c in LANDINGS.items()}
    print(f.write_floor("The Gloam B2: the four pockets under the Rim's shafts.\n" + NOTE, ents, table=GLOAM_B2,
                        roots=list(LANDINGS), backdrop="cave"))


if __name__ == "__main__":
    main()
