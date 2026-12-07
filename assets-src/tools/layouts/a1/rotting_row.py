"""Rotting Row, the ruined house (docs/CLASSIC_SITES_PLAN.md 7.1 site 2, cs02; band B1) -> assets-src/maps/a1-rotting-row.yaml.

  python3 -I assets-src/tools/layouts/a1/rotting_row.py && python3 -I assets-src/tools/build_map.py a1-rotting-row

The fever house on Pravoka's cliff lane (the town door `pravoka_row`). Its roof has fallen into the front hall. In
the back room a loose stone works a false wall (M2, a toggle, and the patch `cs02_false_wall`): it swings open on
the hidden stair room, and a twin stone inside closes it again. Classic shows an empty ruin.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import ROW_1, SiteFloor, art, chest, place, table_lines  # noqa: E402

N = 2
NOTE = ("Concept: a merchant's house on Pravoka's cliff lane, shut up after a fever took the family, its roof fallen "
        "in, with a hidden stair behind a false wall in the back room.\n"
        "Distinct: a front hall open to the sky under a heap of fallen roof; a kitchen and a counting room off it; a "
        "false wall worked by a loose stone on either side.\n"
        "Topology: the town door -> the front hall -> the back room; the false wall (a toggle) -> the stair room -> "
        "B1 (the cellar, the boss).")
W, H = 36, 28
WALL = [(9, 8), (10, 8), (11, 8)]
FW = f"CS{N:02d}_FALSE_WALL"


def stone(text: list[str]) -> dict:
    return {"text": text, "toggleFlag": FW,
            "onText": ["You press the loose stone. With a scrape, a section of the wall swings aside."],
            "offText": ["You press the stone again, and the wall swings back into place."]}


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-rotting-row", "Rotting Row", W, H, script="a1/rotting_row.py", place="house",
                  exit_to=("pravoka", "pravoka_row"))
    g = f.g
    for x0, y0, x1, y1 in ((12, 16, 23, 25), (17, 26, 18, H - 1), (3, 16, 9, 25), (10, 20, 11, 20),
                           (26, 16, 32, 25), (24, 20, 25, 20), (12, 5, 23, 12), (17, 13, 18, 15), (3, 5, 8, 12)):
        g.carve(x0, y0, x1, y1, "_")       # CS-1 fix: the house's rotten floorboards
    g.rect(3, 16, 9, 25, "-")                # the kitchen's beaten-earth floor
    g.set(13, 5, "%")                        # chips of mortar under the loose stone (the hint, CS-1 fix)
    for x, y in ((14, 18), (15, 18), (14, 19), (20, 22), (21, 22), (21, 23), (13, 24), (22, 17), (16, 21)):
        g.set(x, y, "%")                     # the fallen roof
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": "pravoka", "targetEntrance": "pravoka_row"} for x in (17, 18)]
    f.deco([["stairwell_0_0", "stairwell_0_1"], ["stairwell_1_0", "stairwell_1_1"]], 4, 9, walkable_rows=[0])
    f.transitions += [{"x": x, "y": 9, "targetMap": "a1-rotting-row-b1", "targetEntrance": "arrival"} for x in (4, 5)]
    f.deco(art("false_wall_cracked"), *WALL[1], on_wall=True)                     # CS-1 art: the cracked false wall, then swung open
    f.patch("cs02_false_wall", FW, WALL, ground="_", face_objects=[
        {"type": "deco", "parts": art("false_wall_open"), "x": WALL[1][0], "y": WALL[1][1] - 1, "on_wall": True}])
    f.inspect += [{"x": 13, "y": 4, **stone(["One stone in the back wall sits loose in its mortar, chips of it on the "
                                             "floor below.", "Press it?"])},
                  {"x": 7, "y": 4, **stone(["The same loose stone, on this side of the wall.", "Press it?"])},
                  {"x": WALL[-1][0], "y": WALL[-1][1], "text": [
                      {"condition": FW, "text": ["A section of the west wall stands swung aside on a hidden pivot."]},
                      {"text": ["Cold air seeps through the cracks of the west wall here. It sounds hollow when knocked.",
                                "There must be a way to open it. The loose stone in the corner, perhaps."]}]}]
    for i, (x, y) in enumerate(((13, 3), (7, 3))):   # CS-1 fix: the loose stones, drawn (the pack's cracked stone)
        f.wall(art("false_wall_cracked"), x, y + 1)
        # CS-1L (L4): pressed in while the wall stands open; a code-made placeholder (the stone in shadow, `ashen`)
        # until the user's pack has a "loose stone pressed" render (~/temp/ff-game/cs1l/art_needed.md)
        f.patch(f"cs02_stone_pressed_{i}", FW, [(x, y + 1)], ground="F", terrain=1,
                objects=[{"type": "deco", "parts": art("false_wall_cracked"), "x": x, "y": y + 1, "on_wall": True,
                          "style": "ashen"}])
    f.deco([["fireplace_0_0", "fireplace_0_1"], ["fireplace_1_0", "fireplace_1_1"]], 5, 14, on_wall=True)
    for x, y in ((15, 22), (19, 19)):
        f.deco([["table"]], x, y)
    f.deco([["desk"]], 30, 21)
    f.long_bed(29, 18)
    for x, y in ((4, 17), (8, 17)):
        place(f, "barrel_tipped", x, y)
    place(f, "barrels", 31, 24)
    place(f, "bookshelf_ruined", 28, 16)
    place(f, "cobweb", 14, 3)
    place(f, "cobweb", 22, 3)
    place(f, "skeleton_slumped", 3, 12)
    f.look(3, 4, "Scrape marks on the floor run from the east wall of this little room to the stair.",
           "The loose stone by the gap works the wall from this side too.")
    f.look(16, 15, "Rain has come through the broken roof for years. Moss grows between the rotten floorboards.",
           "Through the hole above you see Pravoka's gulls wheeling over the cliff.")
    f.look(4, 15, "The kitchen hearth is cold and choked with ash. A pot still hangs over it.",
           "Whatever was in it has long since turned to dust.")
    f.look(33, 20, "A ledger lies open on the counting room floor, its last page a list of names.",
           "Each name has been struck through but one, and that one has been scratched out.")
    f.npcs += [chest(N, "kitchen", 4, 24), chest(N, "counting_room", 31, 17)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"door": [17, H - 2], "from_b1": [6, 9]}
    print(f.write_floor("Rotting Row: the ruined fever house; the false wall in the back room.\n" + NOTE, ents,
                        table=ROW_1, roots=["from_b1"]))


if __name__ == "__main__":
    main()
