"""The Elfheim Royal Barrow B3 (docs/CLASSIC_SITES_PLAN.md 7.1 site 5, cs05; band B2; design sheet
~/temp/ff-game/cs2/design/site_05.md) -> assets-src/maps/elf-royal-barrow-b3.yaml.

  python3 -I assets-src/tools/layouts/elf/barrow_b3.py && python3 -I assets-src/tools/build_map.py elf-royal-barrow-b3

The King's Barrow. The dark processional (M7) between moonstone wardens runs north to a wall the lamp shows as the
king's great door (`CS05_KING_DOOR`, a 2-wide seam). Beyond the vestibule the hall's one arch is the boss cell: the
Barrow King and his barrow-guard. The king's hall burns with cold blue grave-fire and is lit.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from barrow_common import GLYPH, N, dark, grave_fire, sconce, seam  # noqa: E402
from cs_elf_common import BARROW_B3, SiteFloor, chest, cs2, place, table_lines  # noqa: E402

NOTE = ("Concept: the barrow of Elfheim's first king, who woke when his lamp went out and walks his halls with his "
        "barrow-guard so that no one else comes in.\n"
        "Distinct: a processional of moonstone wardens in the dark; a great door carved with a tree whose roots curl "
        "into a crown, shown only by lamplight; a hall of cold blue grave-fire round an empty bier.\n"
        "Topology: B3 (the stair from B2) -> the processional, the harper's and the champion's tombs (open) -> the "
        "king's door (the lamp) -> the vestibule -> the arch (the boss) -> the king's hall (the boss chest).")
W, H = 44, 36
FK = "CS05_KING_DOOR"
BIER = (20, 3)


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-royal-barrow-b3", "The Royal Barrow B3", W, H, script="elf/barrow_b3.py", place="barrow",
                  exit_to=("elfheim", "elfheim_barrow"))
    g = f.g
    for r in ((15, 2, 28, 6), (21, 7, 21, 8), (19, 9, 24, 10), (19, 14, 24, 28), (14, 29, 29, 33),
              (25, 19, 29, 19), (30, 18, 37, 21), (11, 23, 18, 23), (4, 22, 10, 25)):
        g.carve(*r, "-")
    for x in range(20, 24):
        for y in range(14, 29):
            g.set(x, y, "+")                         # the processional's runner
    for x, y in ((5, 25), (36, 21), (28, 32), (15, 33)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(15, 27, "elf-royal-barrow-b2", "from_b3")
    seam(f, "cs05_king_door", FK, 21, 13, 3, king=True, lines=(
        ["A wall, colder than the rest.", "Something on the far side is waiting."],
        ["The lamp shows a great door in the stone, carved with a tree whose roots curl into a crown.",
         "You set your hands to it. The two leaves part. Pale blue fire burns beyond, round an empty bier."],
        ["The king's great door stands open."]))
    f.look(19, 13, *GLYPH)
    for x in (19, 24):                               # the moonstone wardens of the processional
        for y in (16, 20, 24):
            f.deco(cs2("barrow_warden_statue", 1, 2), x, y, behind_rows=0)
    for x in (17, 27):
        sconce(f, x, 28, False)
    f.look(22, 28, "The processional runs north between its wardens, its runner worn pale by mourners' feet.",
           "At its head the wall is bare and very cold.")
    # the king's hall (lit): the empty bier, grave-fire, the boss chest
    f.deco(cs2("king_bier", 2, 2), *BIER)
    f.inspect.append({"x": BIER[0], "y": BIER[1], "text": [
        {"condition": "PRINCE_AWAKE", "text": ["The king's bier is empty, its shroud of silver leaves torn on the floor.",
                                               "Far above, the prince is awake. Perhaps the old king knew."]},
        {"text": ["The king's bier is empty, its shroud of silver leaves torn on the floor.",
                  "The bier is cold. Somewhere far above, the prince sleeps on."]}]})
    f.look(BIER[0] + 1, BIER[1] + 1, "A harp lies broken at the bier's foot.", "Someone once played the dirge here.")
    for x in (16, 27):
        grave_fire(f, place, x, 1)
    for x in (18, 25):
        sconce(f, x, 1, True)
    f.deco(cs2("grave_goods"), 16, 5)
    f.boss(21, 8, ["barrow_king", "ghast", "ghast"], "The Barrow King rises before his empty bier!")
    f.look(22, 9, "Two warden statues once flanked this arch. One lies shattered across the floor.",
           "Blue light falls through the arch from the hall beyond.")
    # the harper's tomb (west, open) and the champion's tomb (east, open)
    f.deco(cs2("elven_sarcophagus", 1, 2), 6, 22)
    f.deco(cs2("grave_goods"), 9, 22)
    f.look(4, 21, "A harper of the old court lies here, her harp laid on her breast.", "Its strings have long since rotted.")
    f.deco(cs2("elven_sarcophagus", 1, 2), 33, 18)
    f.look(31, 17, "A champion of the first king's guard, laid with his spear across his knees.",
           "\"He held the gate at the king's last battle.\"")
    f.npcs += [chest(N, "harpers_tomb", 9, 25), chest(N, "champions_tomb", 36, 20, last=True),
               chest(N, "kings_hall", 25, 3, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [15, 29], "vestibule": [22, 10], "hall": [21, 6],
            "cs05_anchor_bard": [21, 5]}
    rects = [(0, 7, 43, 35), (0, 0, 14, 6), (29, 0, 43, 6)]
    print(f.write_floor("The Royal Barrow B3: the processional, the king's door and the king's hall.\n" + NOTE, ents,
                        table=BARROW_B3, roots=["vestibule", "hall"], extra={"dark": dark(rects)}))


if __name__ == "__main__":
    main()
