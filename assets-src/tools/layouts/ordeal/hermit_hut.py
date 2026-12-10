"""The Hermit's Hut (docs/CLASSIC_SITES_PLAN.md 7.1 site 18, cs18; band B5) -> assets-src/maps/ord-hermit-hut.yaml.

  python3 -I assets-src/tools/layouts/ordeal/hermit_hut.py && python3 -I assets-src/tools/build_map.py ord-hermit-hut

The hut on the Cardia hermit's islet (design sheet ~/temp/ff-game/cs5/design/site_18.md; the user's ruling 2026-12-09,
CS-L73: the hut, and only the hut, gets a door, overriding Cardia's R1): one room of driftwood and whale rib, quiet (no
fights), its hermit Oddo at home, and one chest (D-CS10). Oddo was a ninja of the Shadow Glen once; his shrine keeps
the clan's scroll.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import OUT, chest, cs5, floor, table_lines  # noqa: E402

N = 18
NOTE = ("Concept: a fisher hermit's hut of driftwood and whale rib on a lonely islet, warm against the sea wind.\n"
        "Distinct: grey-silver driftwood walls hung with nets, rods and drying fish; a sea-stone hearth; a sail "
        "hammock; a black lacquered shrine with a scroll and a single throwing star.\n"
        "Topology: the door -> the room (Oddo by his hearth; the chest by his desk).")
W, H = 20, 16

ODDO = {"id": "ord_hermit_oddo", "sprite": "old_man", "x": 12, "y": 7, "dialog": [
    {"condition": "CHEST_CS18_HERMIT", "text": [
        "Oddo: Keep it. A man who has given up the blade has no use for what goes with it.",
        "Oddo: If you pass the glen by the crescent lake, tell them old Oddo still fishes. They will not believe you."]},
    {"text": [
        "Oddo: Visitors. The dragons never knock, so you must be people. Sit; the stew is mostly fish.",
        "Oddo: Once I wore black and walked on rooftops for the Shadow Glen. Now I walk on nothing but this islet.",
        "Oddo: The chest by my desk holds what I kept of that life. Take it; it should see the world again."]}]}


def build():
    f = floor(N, "ord-hermit-hut", "The Hermit's Hut", W, H, "ordeal/hermit_hut.py", "hut", (OUT, "ord_hermit"))
    g = f.g
    g.carve(3, 4, 16, 11, "_")                                 # the room, driftwood boards
    g.carve(9, 12, 10, H - 1, "-")                             # the doorway
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "ord_hermit"} for x in (9, 10)]
    f.deco(cs5("rib_arch", 2, 2), 5, 9)
    f.deco(cs5("hut_hearth", 2, 2), 11, 4)
    f.deco(cs5("net_wall", 2, 1), 4, 3, on_wall=True)
    f.deco(cs5("rod_rack", 1, 2), 7, 2, on_wall=True)
    f.deco(cs5("drying_line", 2, 1), 14, 3, on_wall=True)
    f.deco(cs5("sail_hammock", 2, 1), 3, 6)
    f.deco(cs5("scroll_desk", 2, 1), 14, 8)
    f.deco(cs5("fish_barrel"), 3, 11)
    f.deco(cs5("fish_barrel"), 16, 11)
    f.deco(cs5("ninja_shrine", 1, 2), 16, 4)
    f.look(16, 5, "A small black shrine. Inside, a scroll tied with red cord and a single throwing star.",
           "The scroll's seal is the Shadow Glen's.")
    f.npcs += [ODDO, chest(N, "hermit", 16, 9, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [9, 12], "cs18_anchor_ninja": [15, 6]}
    print(f.write_floor("The Hermit's Hut: one room, its hermit and his chest.\n" + NOTE, ents, table=None,
                        backdrop="shoreline", music="town"))


if __name__ == "__main__":
    main()
